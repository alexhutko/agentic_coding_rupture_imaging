"""Coordinate physical FDSN requests across earthquakes on one host.

A short SQLite transaction admits one request. It never holds the database
lock during a transfer. The text file beside the project shows waiting and
active requests from every process, including routing and station metadata.
"""

import os
import fcntl
import sqlite3
import time
from contextlib import asynccontextmanager, contextmanager, closing
from datetime import datetime, timezone
from pathlib import Path
from tempfile import NamedTemporaryFile
from threading import Lock
from urllib.parse import urlsplit
from uuid import uuid4
from weakref import finalize

import requests

CHECKOUT = Path(__file__).resolve().parents[1]
# The processing host shares one queue across checkouts. A visitor writes
# inside the checkout by default, even when its parent is read-only.
_host_root = CHECKOUT.parent if (CHECKOUT.parent / ".status/downloads/queue.sqlite3").is_file() else CHECKOUT
PROJECT = Path(os.environ.get("RUPTURE_DOWNLOAD_ROOT", _host_root)).resolve()
START_INTERVAL = 0.1
CENTER_SLOTS = 3
# Set on 2026-12-09. The weekly comparison with 200-station requests and the
# eight-earthquake test showed two kinds of loss at the earlier limits (10 s
# connect, 20 s pause and 40 s per request for every 80 stations):
#  * INGV sends steadily but slowly (about 0.75 s per earthquake record). Every
#    one of its requests that failed was cut off at the one-request limit while
#    data were still arriving. A request that is receiving data is therefore no
#    longer cut off; only a pause, or the end of the pass's network time, ends it.
#  * EarthScope needs about 0.25-0.3 s per station before its first byte, right
#    at the old 20 s per 80 stations. The pause and connect limits are doubled.
CONNECT_TIMEOUT = 20.0
READ_TIMEOUT = 40.0
# The pause limit applies to a request of REFERENCE_ROWS stations and grows in
# proportion for larger requests: a data center can need longer to assemble
# 200 six-minute records before the first byte arrives.
REFERENCE_ROWS = 80
# Instrument responses are asked for separately from the seismograms. Two
# centers assemble them one station at a time before sending anything: SCEDC
# takes about 1.4 s per station and NCEDC 1.2 s (2,640 requests on December 9,
# 2026), so no SCEDC request for more than 30 stations ever finished within the
# pause limit. Their response requests start at 20 stations. At every center a
# response request that times out or is too large is split in halves, down to
# MIN_RESPONSE_ROWS, without counting as a failure of the center.
RESPONSE_ROWS = {"service.scedc.caltech.edu": 20, "service.ncedc.org": 20}
MIN_RESPONSE_ROWS = 10
ROUTE_READ_TIMEOUT = 60.0
# The stall and budget clocks count only time while at least one of this
# earthquake's own requests is in flight. Waiting behind other earthquakes for
# a slot at a data center does not use them.
STALL = 60.0
BUDGET = 280.0
GRACE = 20.0
# Earthquakes allowed to download at the same time on this host. Others wait
# their turn before their first waveform request.
EVENT_SLOTS = int(os.environ.get("RUPTURE_DOWNLOAD_EVENTS", "2"))
# A safety limit on the wall-clock length of one pass, including waits.
PASS_WALL_LIMIT = 1800.0

# Host names whose TLS certificate names a different host for the same service.
# Requests to the left-hand name fail certificate verification.
CERTIFICATE_HOSTS = {"eida-service.koeri.boun.edu.tr": "eida.koeri.boun.edu.tr"}


class DownloadStopped(requests.RequestException):
    """Admission or an active request stopped under the operator's limits.

    ``sent`` records whether the request had already been transmitted. A
    request stopped while waiting for a slot was never sent to the data center.
    """

    sent = False


class ConfigurationError(requests.RequestException):
    """The request could not be made as configured (for example a certificate
    that names another host). This is not an outage at the data center."""


def certified_url(url):
    """Replace a host name with the name its data center's certificate covers."""
    parts = urlsplit(url)
    host = (parts.hostname or "").lower()
    if host in CERTIFICATE_HOSTS:
        netloc = parts.netloc.replace(parts.hostname, CERTIFICATE_HOSTS[host])
        return parts._replace(netloc=netloc).geturl()
    return url


def center_name(url):
    host = (urlsplit(url).hostname or url).lower().rstrip(".")
    if host in {
        "service.earthscope.org",
        "service.iris.edu",
        "data.earthscope.org",
        "ds.iris.edu",
    }:
        return "earthscope"
    if host in {
        "ws.resif.fr",
        "ws-eida.resif.fr",
        "ws.epos-france.fr",
        "seisdata.epos-france.fr",
    }:
        return "eida-france"
    if host in {"eida.koeri.boun.edu.tr", "eida-service.koeri.boun.edu.tr"}:
        return "koeri"
    if host in {"geofon.gfz-potsdam.de", "geofon.gfz.de"}:
        return "geofon"
    return host


def process_start(pid):
    """Linux start tick distinguishes a live worker from a reused process ID."""
    try:
        fields = Path(f"/proc/{pid}/stat").read_text().rsplit(")", 1)[1].split()
        return fields[19] if fields[0] != "Z" else ""
    except (FileNotFoundError, ProcessLookupError):
        return ""


def utc(epoch):
    return datetime.fromtimestamp(epoch, timezone.utc).isoformat(
        timespec="microseconds"
    )


class RequestQueue:
    def __init__(self, directory=None, display=None):
        directory = (
            Path(directory)
            if directory is not None
            else PROJECT / ".status" / "downloads"
        )
        directory.mkdir(mode=0o700, parents=True, exist_ok=True)
        self.db = directory / "queue.sqlite3"
        self.display = (
            Path(display) if display else PROJECT / "current_download_requests"
        )
        self.pid = os.getpid()
        self.identity = process_start(self.pid)
        self.mutex = directory / "queue.lock"
        # WAL readers can inspect a different event's 429 while a writer admits
        # a request. flock fairly serializes only the small metadata updates.
        with self.mutex.open("a") as handle:
            fcntl.flock(handle, fcntl.LOCK_EX)
            # Closing the last SQLite connection checkpoints and unlinks its
            # write-ahead log. On a busy shared disk that can take much longer
            # than a remote reply. Keep one idle connection for this queue's
            # lifetime; each transaction below still has its own connection.
            journal = sqlite3.connect(self.db, timeout=30, check_same_thread=False)
            finalize(self, journal.close)
            journal.execute("PRAGMA journal_mode=WAL").fetchall()
        with self.transaction() as db:
            db.execute("""CREATE TABLE IF NOT EXISTS requests (
                       id INTEGER PRIMARY KEY AUTOINCREMENT, pid INTEGER, identity TEXT, run TEXT,
                       event TEXT, center TEXT, service TEXT, rows INTEGER, queued REAL, started REAL)""")
            db.execute("""CREATE TABLE IF NOT EXISTS blocks (
                       center TEXT PRIMARY KEY, since REAL, until REAL, reason TEXT)""")
            if "campaign" not in {
                r[1] for r in db.execute("PRAGMA table_info(requests)")
            }:
                db.execute("ALTER TABLE requests ADD COLUMN campaign TEXT")
            db.execute("""CREATE TABLE IF NOT EXISTS retired (
                       campaign TEXT, center TEXT, PRIMARY KEY (campaign, center))""")
            db.execute(
                "CREATE TABLE IF NOT EXISTS health (center TEXT PRIMARY KEY, failures INTEGER)"
            )
            db.execute("""CREATE TABLE IF NOT EXISTS turns (
                       run TEXT PRIMARY KEY, event TEXT, pid INTEGER, identity TEXT,
                       queued REAL, admitted REAL)""")
            self.prune(db)
            self.show(db)

    @contextmanager
    def transaction(self):
        with self.mutex.open("a") as handle:
            fcntl.flock(handle, fcntl.LOCK_EX)
            with closing(
                sqlite3.connect(self.db, timeout=30, isolation_level=None)
            ) as db:
                db.execute("PRAGMA synchronous=NORMAL")
                db.execute("BEGIN IMMEDIATE")
                try:
                    yield db
                    db.commit()
                except BaseException:
                    db.rollback()
                    raise

    @staticmethod
    def prune(db):
        for table in ("requests", "turns"):
            for pid, identity in db.execute(
                f"SELECT DISTINCT pid,identity FROM {table}"
            ).fetchall():
                if process_start(pid) != identity:
                    db.execute(
                        f"DELETE FROM {table} WHERE pid=? AND identity=?", (pid, identity)
                    )

    def show(self, db):
        rows = db.execute("""SELECT CASE WHEN started IS NULL THEN 'waiting' ELSE 'active' END,
                          center,event,service,rows,queued,started,pid FROM requests ORDER BY id""")
        now = time.time()
        paused = db.execute(
            "SELECT center,until,reason FROM blocks WHERE until>? ORDER BY center",
            (now,),
        ).fetchall()
        with NamedTemporaryFile("w", dir=self.display.parent, delete=False) as f:
            try:
                print(
                    "# UTC",
                    utc(now),
                    "| global starts >= 0.1 s apart | <= 3 active per center"
                    f" | <= {EVENT_SLOTS} earthquakes downloading",
                    file=f,
                )
                for event, admitted, queued in db.execute(
                    "SELECT event,admitted,queued FROM turns ORDER BY admitted IS NULL, queued"
                ):
                    print(
                        "# download turn:",
                        event,
                        "downloading since " + utc(admitted)
                        if admitted
                        else "waiting for a download turn since " + utc(queued),
                        file=f,
                    )
                health = db.execute(
                    "SELECT failures FROM health WHERE center='earthscope'"
                ).fetchone()
                if health and health[0] >= 3:
                    print(
                        "# EarthScope controls inconclusive; new earthquakes await a shared service check.",
                        file=f,
                    )
                for center, until, reason in paused:
                    print(
                        "#",
                        center,
                        reason,
                        "independent runs eligible after",
                        utc(until),
                        file=f,
                    )
                for campaign, center in db.execute(
                    "SELECT campaign,center FROM retired ORDER BY center,campaign"
                ):
                    print(
                        "#",
                        center,
                        "retired for catalog run",
                        campaign,
                        "after HTTP 429",
                        file=f,
                    )
                print(
                    "state",
                    "center",
                    "event",
                    "service",
                    "channels",
                    "queued_utc",
                    "admitted_utc",
                    "pid",
                    sep="\t",
                    file=f,
                )
                for state, center, event, service, count, queued, started, pid in rows:
                    print(
                        state,
                        center,
                        event,
                        service,
                        count,
                        utc(queued),
                        utc(started) if started else "-",
                        pid,
                        sep="\t",
                        file=f,
                    )
                f.flush()
                os.fchmod(f.fileno(), 0o644)
                os.replace(f.name, self.display)
            finally:
                Path(f.name).unlink(missing_ok=True)

    def block(self, center, reason, seconds, campaign=None):
        now = time.time()
        with self.transaction() as db:
            if reason == "HTTP 429":
                if campaign:
                    db.execute(
                        "INSERT OR IGNORE INTO retired VALUES(?,?)", (campaign, center)
                    )
                db.execute(
                    """INSERT OR IGNORE INTO retired SELECT DISTINCT campaign,?
                              FROM requests WHERE campaign IS NOT NULL""",
                    (center,),
                )
            db.execute(
                """INSERT INTO blocks VALUES(?,?,?,?) ON CONFLICT(center) DO UPDATE SET
                       since=excluded.since,until=MAX(blocks.until,excluded.until),
                       reason=CASE WHEN blocks.reason='HTTP 429' AND blocks.until>excluded.since
                       THEN blocks.reason ELSE excluded.reason END""",
                (center, now, now + seconds, reason),
            )
            self.show(db)

    @staticmethod
    def blocked(db, center, run, service=None):
        if db.execute(
            "SELECT 1 FROM retired WHERE campaign=? AND center=?",
            (run.campaign, center),
        ).fetchone():
            return "HTTP 429; center retired for this catalog run"
        row = db.execute(
            "SELECT reason FROM blocks WHERE center=? AND until>?",
            (center, run.created),
        ).fetchone()
        if (
            row
            and service == "availability"
            and row[0] == "empty known waveform minute"
        ):
            return None
        return row[0] if row else None

    @contextmanager
    def reader(self):
        """Keep SQLite's last-reader WAL cleanup clear of a simultaneous queue update."""
        with self.mutex.open("a") as handle:
            fcntl.flock(handle, fcntl.LOCK_SH)
            with closing(sqlite3.connect(self.db, timeout=5)) as db:
                yield db

    @contextmanager
    def download_turn(self, run):
        """Hold one of EVENT_SLOTS host-wide download turns for this earthquake.

        A turn is an exclusive lock on a small file, released when the block
        ends or the process exits. The earthquake's network clocks do not run
        while it waits. The waiting and admitted earthquakes are listed in
        current_download_requests.
        """
        handle = None
        waiting_since = time.time()
        with self.transaction() as db:
            db.execute(
                "INSERT OR REPLACE INTO turns VALUES(?,?,?,?,?,?)",
                (run.token, run.event, self.pid, self.identity, waiting_since, None),
            )
            self.show(db)
        try:
            while handle is None:
                for i in range(max(1, EVENT_SLOTS)):
                    candidate = self.mutex.with_name(f"event-turn-{i}.lock").open("a")
                    try:
                        fcntl.flock(candidate, fcntl.LOCK_EX | fcntl.LOCK_NB)
                        handle = candidate
                        break
                    except BlockingIOError:
                        candidate.close()
                if handle is None:
                    time.sleep(0.5)
            run.turn_wait_s += time.time() - waiting_since
            with self.transaction() as db:
                db.execute("UPDATE turns SET admitted=? WHERE run=?", (time.time(), run.token))
                self.show(db)
            yield
        finally:
            if handle is not None:
                handle.close()
            with self.transaction() as db:
                db.execute("DELETE FROM turns WHERE run=?", (run.token,))
                self.show(db)

    def check_block(self, center, run, service=None):
        with self.reader() as db:
            reason = self.blocked(db, center, run, service)
        if reason:
            raise DownloadStopped(f"{center}: {reason}")

    def retired(self, campaign, center):
        with self.reader() as db:
            return (
                db.execute(
                    "SELECT 1 FROM retired WHERE campaign=? AND center=?",
                    (campaign, center),
                ).fetchone()
                is not None
            )

    def waiting_time(self, center):
        with self.reader() as db:
            row = db.execute(
                "SELECT until FROM blocks WHERE center=?", (center,)
            ).fetchone()
        return max(0, row[0] - time.time()) if row else 0.0

    def control_result(self, verified):
        """Consecutive failed earthquake preflights across this host; a success clears them."""
        with self.transaction() as db:
            db.execute(
                """INSERT INTO health VALUES('earthscope',?) ON CONFLICT(center)
                       DO UPDATE SET failures=CASE WHEN excluded.failures=0 THEN 0 ELSE failures+1 END""",
                (0 if verified else 1,),
            )

    def control_failures(self):
        with self.reader() as db:
            row = db.execute(
                "SELECT failures FROM health WHERE center='earthscope'"
            ).fetchone()
        return row[0] if row else 0

    @contextmanager
    def preflight_turn(self, run):
        """Allow one fresh earthquake preflight during recovery from an EarthScope outage."""
        with self.mutex.with_name("earthscope-preflight.lock").open("a") as handle:
            while True:
                run.check("earthscope")
                try:
                    fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
                    break
                except BlockingIOError:
                    time.sleep(0.1)
            while delay := self.waiting_time("earthscope-preflight"):
                run.check("earthscope")
                time.sleep(min(delay, 0.25))
            yield

    @asynccontextmanager
    async def pace(self, run, center, service, phase):
        """Space client dispatch and header transmission even if workers were descheduled.

        The system can deschedule a worker after its database reservation. Set
        each clock in the HTTP client callback itself. The header clock also
        covers connections to different centers that finish TLS at the same time.
        Both short locks are released before waiting for the remote response.
        """
        import asyncio

        with self.mutex.with_name(phase + ".clock").open("a+") as clock:
            while True:
                run.check(center)
                try:
                    fcntl.flock(clock, fcntl.LOCK_EX | fcntl.LOCK_NB)
                    break
                except BlockingIOError:
                    await asyncio.sleep(0.015)
            clock.seek(0)
            last = float(clock.read() or 0)
            now = time.monotonic()
            if last <= now < last + START_INTERVAL:
                await asyncio.sleep(last + START_INTERVAL - now)
            run.check(center)
            self.check_block(center, run, service)
            yield
            # Store the release time after the receipt timestamp. If the worker
            # was preempted during dispatch, the next one still observes 0.1 s.
            clock.seek(0)
            clock.truncate()
            clock.write(str(time.monotonic()))
            clock.flush()

    @contextmanager
    def slot(self, run, center, service, count):
        run.begin()
        run.check(center)
        with self.transaction() as db:
            self.prune(db)
            if reason := self.blocked(db, center, run, service):
                self.show(db)
                raise DownloadStopped(f"{center}: {reason}")
            ticket = db.execute(
                "INSERT INTO requests(pid,identity,run,event,center,service,rows,queued,campaign) VALUES(?,?,?,?,?,?,?,?,?)",
                (
                    self.pid,
                    self.identity,
                    run.token,
                    run.event,
                    center,
                    service,
                    count,
                    time.time(),
                    run.campaign,
                ),
            ).lastrowid
            self.show(db)
        last_prune = time.monotonic()
        try:
            while True:
                run.check(center)
                with self.transaction() as db:
                    if reason := self.blocked(db, center, run, service):
                        raise DownloadStopped(f"{center}: {reason}")
                    if time.monotonic() - last_prune >= 1:
                        self.prune(db)
                        last_prune = time.monotonic()
                    active, first = db.execute(
                        """SELECT count(started),min(CASE WHEN started IS NULL THEN id END)
                                              FROM requests WHERE center=?""",
                        (center,),
                    ).fetchone()
                    if active < CENTER_SLOTS and first == ticket:
                        run.check(center)
                        db.execute(
                            "UPDATE requests SET started=? WHERE id=?",
                            (time.time(), ticket),
                        )
                        self.show(db)
                        break
                time.sleep(0.1)
            yield
        finally:
            with self.transaction() as db:
                db.execute("DELETE FROM requests WHERE id=?", (ticket,))
                self.show(db)


class DownloadRun:
    """One earthquake (or one pass for it), across all its providers, redirects,
    retries and diagnostics.

    Two clocks limit a pass, and both count only *network time*: seconds during
    which at least one of this run's requests is in flight. Time spent waiting
    for a download turn, for a slot behind other earthquakes, or on local work
    does not count.

    * stall: stop when ``stall`` seconds of network time pass without new data.
    * budget: start no new request after ``budget`` seconds of network time.
      A request in flight may continue for ``grace`` seconds more.
    """

    def __init__(
        self,
        event="public-archive",
        queue=None,
        *,
        stall=STALL,
        budget=BUDGET,
        grace=GRACE,
        wall_limit=PASS_WALL_LIMIT,
    ):
        self.event = str(event)
        self.token = uuid4().hex
        self.campaign = os.environ.get("RUPTURE_DOWNLOAD_RUN") or self.token
        self.created = time.time()
        self.created_monotonic = time.monotonic()
        self.started = None
        self.history = []
        self.stall, self.budget, self.grace = stall, budget, grace
        self.wall_limit = wall_limit
        self.errors = {}
        self.configuration = {}
        self.stopped = ""
        self.bytes = 0
        self.starts = 0
        self.turn_wait_s = 0.0
        self.slot_wait_s = 0.0
        # The stall limit grows with the largest requests in use, like the
        # per-request limits (see REFERENCE_ROWS).
        self.stall_scale = 1.0
        self._active = 0
        self._active_since = None
        self._network = 0.0
        self._data_mark = 0.0
        self._queue = queue
        self._lock = Lock()
        self._first_earthscope = None

    @property
    def queue(self):
        with self._lock:
            if self._queue is None:
                self._queue = RequestQueue()
            return self._queue

    def begin(self):
        """Note the first live exchange. The clocks start with the first request in flight."""
        with self._lock:
            if self.started is None:
                self.started = time.monotonic()

    def _network_time(self, now):
        return self._network + (now - self._active_since if self._active else 0.0)

    def network_time(self):
        with self._lock:
            return self._network_time(time.monotonic())

    def request_started(self):
        with self._lock:
            if self._active == 0:
                self._active_since = time.monotonic()
            self._active += 1

    def request_finished(self):
        with self._lock:
            self._active -= 1
            if self._active == 0:
                self._network += time.monotonic() - self._active_since
                self._active_since = None

    def finished_request(self, record):
        with self._lock:
            self.history.append(record)
            if "wait_s" in record:
                self.slot_wait_s += float(record["wait_s"])

    def check(self, center=None, active=False):
        now = time.monotonic()
        with self._lock:
            network = self._network_time(now)
            if (
                self.started is not None
                and not self.stopped
                and network - self._data_mark >= self.stall * self.stall_scale
            ):
                self.stopped = (
                    "no data from any center for %g s of network time"
                    % (self.stall * self.stall_scale)
                )
            if self.stopped:
                raise DownloadStopped(self.stopped)
            if network >= self.budget + (self.grace if active else 0):
                raise DownloadStopped("event acquisition budget reached")
            if (
                self.started is not None
                and self.wall_limit
                and now - self.started >= self.wall_limit
            ):
                raise DownloadStopped("pass wall-clock limit reached")
            if center in self.configuration:
                raise DownloadStopped(f"{center}: {self.configuration[center]}")
            if self.errors.get(center, 0) >= 3:
                raise DownloadStopped(f"{center}: three request errors in this event")

    def received(self, n):
        with self._lock:
            self._data_mark = self._network_time(time.monotonic())
            self.bytes += n

    def error(self, center):
        with self._lock:
            self.errors[center] = self.errors.get(center, 0) + 1

    def misconfigured(self, center, reason):
        """Record a configuration problem. The center is skipped for this run,
        and the problem does not count as a data-center failure."""
        with self._lock:
            self.configuration.setdefault(center, reason)

    def admitted(self, center, kind):
        with self._lock:
            self.starts += 1
            if (
                center == "earthscope"
                and kind in ("waveform", "station")
                and self._first_earthscope is not None
            ):
                self._first_earthscope.set()

    def receipt(self):
        now = time.monotonic()
        with self._lock:
            network = self._network_time(now)
        budget_reached = network >= self.budget
        return dict(
            event_elapsed_s=round(now - self.created_monotonic, 1),
            download_elapsed_s=round(network, 1),
            turn_wait_s=round(self.turn_wait_s, 1),
            slot_wait_s=round(self.slot_wait_s, 1),
            http_request_starts=self.starts,
            http_bytes_received=self.bytes,
            download_stop=self.stopped
            or (
                "event acquisition budget reached"
                if budget_reached
                else "available routes exhausted"
                if self.starts
                else "no live exchanges"
            ),
            provider_errors=", ".join(
                f"{h}={n}" for h, n in sorted(self.errors.items())
            )
            or "none",
            configuration_errors=" | ".join(
                f"{h}: {r}" for h, r in sorted(self.configuration.items())
            )
            or "none",
        )
