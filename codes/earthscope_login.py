"""Use the EarthScope user name and password in ~/.earthscope_credentials for waveform downloads.

From December 15, 2026 EarthScope limits downloads without an account to 1 GiB per day for each
internet address. The user must add their own login: https://www.earthscope.org/user, "Credentials"
tab, "CREATE FDSNWS CREDENTIALS", saved as two lines

    username=...
    password=...

and made private with  chmod 600 ~/.earthscope_credentials

EarthScope accepts it by digest authentication at .../dataselect/1/queryauth: its answer to a request
without a login contains a one-time text (a "nonce"), and the login is sent mixed with that text, never
in readable form. One such text is used for several requests, and replaced after RENEW seconds.

This module is the only code that reads the file. The values stay in memory and are never printed, logged
or written. Only the mixed form goes out, and only to EarthScope's waveform address. Without the file,
or when EarthScope refuses the login, downloads continue without an account.
"""
import os
from pathlib import Path
import sys
import threading
import time

import requests
from requests.auth import HTTPDigestAuth
from requests.utils import parse_dict_header

OPEN = "https://service.earthscope.org/fdsnws/dataselect/1/query"        # address without a login
LOGIN = "https://service.earthscope.org/fdsnws/dataselect/1/queryauth"   # address with a login
RENEW = 60.0      # use one nonce at most this long (seconds)
WAIT = 600.0      # after a failed login, continue without one for this long

_lock = threading.Lock()
_digest, _made, _off_until, _refused = None, 0.0, 0.0, 0


def credentials_file():
    return Path(os.environ.get("EARTHSCOPE_CREDENTIALS", Path.home() / ".earthscope_credentials"))


def _read():
    """(user name, password), or (None, None). Silent about the values."""
    try:
        text = credentials_file().read_text()
    except OSError:
        return None, None
    found = {}
    for line in text.splitlines():
        name, equals, value = line.partition("=")
        if equals:
            found[name.strip().lower()] = value.strip()
    return found.get("username") or None, found.get("password") or None


def _challenge():
    """Ask EarthScope for a new nonce. Returns a digest object ready to sign requests, or None."""
    user, password = _read()
    if not (user and password):
        return None
    try:
        answer = requests.post(LOGIN, data=b"", timeout=20)
        header = answer.headers.get("WWW-Authenticate", "")
    except requests.RequestException:
        return None
    if answer.status_code != 401 or not header.lower().startswith("digest "):
        return None
    digest = HTTPDigestAuth(user, password)
    digest.init_per_thread_state()
    state = digest._thread_local
    return digest, parse_dict_header(header[7:]), dict(last_nonce="", nonce_count=0), state


def signed(url):
    """(address, headers) for one POST request: with the login when it is available, otherwise unchanged."""
    global _digest, _made, _off_until
    if url != OPEN:
        return url, {}
    with _lock:
        now = time.monotonic()
        if now < _off_until:
            return url, {}
        if _digest is None or now - _made > RENEW:
            _digest, _made = _challenge(), now
            if _digest is None:
                _off_until = now + WAIT
                print("EarthScope: no usable login; downloading without an account (1 GiB per day)", file=sys.stderr)
                return url, {}
        digest, challenge, count, _ = _digest
        digest.init_per_thread_state()                  # requests keeps these values per thread; set them here
        state = digest._thread_local
        state.chal, state.last_nonce, state.nonce_count = challenge, count["last_nonce"], count["nonce_count"]
        header = digest.build_digest_header("POST", LOGIN)
        count.update(last_nonce=state.last_nonce, nonce_count=state.nonce_count)
        return LOGIN, {"Authorization": header}


def accepted():
    global _refused
    _refused = 0


def rejected():
    """EarthScope answered 401. The nonce may be too old: get a new one. After two refusals in a row the
    login itself is wrong, and the next requests go without it."""
    global _digest, _off_until, _refused
    with _lock:
        _digest = None
        _refused += 1
        if _refused >= 2:
            _off_until, _refused = time.monotonic() + WAIT, 0
            print("EarthScope refused the saved login; downloading without an account (1 GiB per day)", file=sys.stderr)


if __name__ == "__main__":
    # One minute of one station, with the login: python codes/earthscope_login.py
    row = b"IU ANMO 00 BHZ 2025-06-01T00:00:00 2025-06-01T00:01:00\n"
    address, login = signed(OPEN)
    reply = requests.post(address, data=row, headers=login, timeout=30)
    good = address == LOGIN and reply.status_code == 200 and len(reply.content) > 0
    print("EarthScope login accepted" if good else f"EarthScope login not used or refused (HTTP {reply.status_code})")
    raise SystemExit(0 if good else 1)
