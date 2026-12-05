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
CONNECT_TIMEOUT = 10.0
READ_TIMEOUT = 20.0
REQUEST_DEADLINE = 40.0
ROUTE_READ_TIMEOUT = 60.0
STALL = 60.0
BUDGET = 280.0
GRACE = 20.0


class DownloadStopped(requests.RequestException):
    """Admission or an active request stopped under the operator's limits."""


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
        for pid, identity in db.execute(
            "SELECT DISTINCT pid,identity FROM requests"
        ).fetchall():
            if process_start(pid) != identity:
                db.execute(
                    "DELETE FROM requests WHERE pid=? AND identity=?", (pid, identity)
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
                    "| global starts >= 0.1 s apart | <= 3 active per center",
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
    """One earthquake, across all its providers, redirects, retries and diagnostics."""

    def __init__(
        self,
        event="public-archive",
        queue=None,
        *,
        stall=STALL,
        budget=BUDGET,
        grace=GRACE,
    ):
        self.event = str(event)
        self.token = uuid4().hex
        self.campaign = os.environ.get("RUPTURE_DOWNLOAD_RUN") or self.token
        self.created = time.time()
        self.created_monotonic = time.monotonic()
        self.started = self.last_data = self.last_exchange = None
        self.history = []
        self.stall, self.budget, self.grace = stall, budget, grace
        self.errors = {}
        self.stopped = ""
        self.bytes = 0
        self.starts = 0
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
        """Start the event network limits on its first live lookup, including queue wait."""
        with self._lock:
            if self.started is None:
                self.started = self.last_data = time.monotonic()

    def finished_request(self, record):
        with self._lock:
            self.history.append(record)
            self.last_exchange = time.monotonic()

    def check(self, center=None, active=False):
        now = time.monotonic()
        with self._lock:
            if (
                self.started is not None
                and not self.stopped
                and now - self.last_data >= self.stall
            ):
                self.stopped = "no data from any center for %g s" % self.stall
            if self.stopped:
                raise DownloadStopped(self.stopped)
            if self.started is not None and now - self.started >= self.budget + (
                self.grace if active else 0
            ):
                raise DownloadStopped("event acquisition budget reached")
            if self.errors.get(center, 0) >= 3:
                raise DownloadStopped(f"{center}: three request errors in this event")

    def received(self, n):
        with self._lock:
            self.last_data = time.monotonic()
            self.bytes += n

    def error(self, center):
        with self._lock:
            self.errors[center] = self.errors.get(center, 0) + 1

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
        elapsed = (
            0.0
            if self.started is None
            else (self.last_exchange or self.started) - self.started
        )
        if self.stopped and self.started is not None:
            elapsed = max(
                elapsed,
                min(now - self.started, self.last_data - self.started + self.stall),
            )
        return dict(
            event_elapsed_s=round(now - self.created_monotonic, 1),
            download_elapsed_s=round(elapsed, 1),
            http_request_starts=self.starts,
            http_bytes_received=self.bytes,
            download_stop=self.stopped
            or (
                "event acquisition budget reached"
                if self.started is not None and now - self.started >= self.budget
                else "available routes exhausted"
                if self.starts
                else "no live exchanges"
            ),
            provider_errors=", ".join(
                f"{h}={n}" for h, n in sorted(self.errors.items())
            )
            or "none",
        )
