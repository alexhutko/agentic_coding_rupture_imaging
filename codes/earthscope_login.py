"""Use an EarthScope account for waveform downloads, when one is set up on this computer.

From December 15, 2026 EarthScope limits downloads without an account to 1 GiB
per day for each internet address. With a free account the limit is 1 TiB per day.
EarthScope's own program keeps the login:

    pip install earthscope-cli
    es login                      (once; opens a web page to sign in)

This module asks that program for the current access token and renews it before it
expires. The token is kept in memory only. It is never printed, logged or written
to disk, and federated.py sends it only to EarthScope's waveform address.
Without a login, downloads work as before under the anonymous limit.
"""
import base64
import json
import shutil
import subprocess
import sys
import threading
import time
from pathlib import Path
from urllib.parse import urlsplit

HOST = "service.earthscope.org"
PATH = "/fdsnws/dataselect/1/query"
RENEW = 300.0  # ask for a new token this many seconds before the old one expires
WAIT = 600.0  # after a failed attempt, continue without a login for this long

_lock = threading.Lock()
_token, _until = None, 0.0


def _program():
    """The `es` program, on the search path or beside the running Python."""
    beside = Path(sys.executable).parent / "es"
    return shutil.which("es") or (str(beside) if beside.is_file() else None)


def _expires(token):
    """Expiry time written in the token (seconds since 1970)."""
    body = token.split(".")[1]
    return float(json.loads(base64.urlsafe_b64decode(body + "=" * (-len(body) % 4)))["exp"])


def access_token():
    """The current EarthScope access token, or None to download without an account."""
    global _token, _until
    with _lock:
        now = time.time()
        if now < _until:
            return _token
        _token, _until = None, now + WAIT
        program = _program()
        if program is None:
            return None
        try:
            reply = subprocess.run(
                [program, "user", "get-access-token"], stdin=subprocess.DEVNULL,
                capture_output=True, text=True, timeout=60)
            token = reply.stdout.strip() if reply.returncode == 0 else ""
            expires = _expires(token)
        except (OSError, subprocess.SubprocessError, ValueError, IndexError, KeyError):
            print("EarthScope login not available. Downloading without an account "
                  "(limit 1 GiB per day). Run `es login` to sign in.", file=sys.stderr)
            return None
        if expires - RENEW > now:
            _token, _until = token, expires - RENEW
        return _token


def rejected():
    """EarthScope refused the token (HTTP 401). Continue without it for a while."""
    global _token, _until
    with _lock:
        _token, _until = None, time.time() + WAIT


def headers(url):
    """Login header for EarthScope's waveform service. Empty for every other address."""
    parts = urlsplit(url)
    if (parts.scheme, parts.netloc.lower(), parts.path) != ("https", HOST, PATH):
        return {}
    token = access_token()
    return {"Authorization": f"Bearer {token}"} if token else {}
