"""Is everything ready?   env/bin/python tools/check.py

Looks for the Python packages, QSSP, FFmpeg, the map files and the EarthScope login, asks each of three data
centers for one minute of one station, asks USGS for its earthquake list, and shows the limits. Changes nothing.
"""
from concurrent.futures import ThreadPoolExecutor
from importlib import import_module
import os
from pathlib import Path
import shutil
import sys
import time
import warnings

warnings.filterwarnings("ignore")
ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "operations"), str(ROOT / "codes")]
good = True


def say(name, ok, text=""):
    global good
    good = good and ok
    print(f"{name}: {'in place' if ok else 'MISSING'}{' ' + text if text else ''}")


for package in "obspy numpy scipy matplotlib contourpy numba clarabel pyproj PIL pypdf requests aiohttp psutil".split():
    try:
        import_module(package)
    except ImportError as error:
        say(package, False, f"({error})")
for program in "run_rupture_imaging run_BP compare_imaging wphase_magnitude run_multi_cmt".split():
    try:
        import_module(program)
    except Exception as error:  # noqa: BLE001
        say("codes/" + program + ".py", False, f"({type(error).__name__}: {error})")
say("QSSP, for the long-period Green's functions", os.access(ROOT / "data/greens/qssp", os.X_OK))
made = len(list((ROOT / "data/greens").glob("PREM_*km.npz")))
say("Green's functions", made >= 74, f"({made} of 74 depths)")
say("FFmpeg, for movies", shutil.which("ffmpeg") is not None)
say("Map files", all((ROOT / "map_data" / f).is_file() for f in ("coast_10m.txt", "coast_110m.txt")))

import requests  # noqa: E402
import earthscope_login  # noqa: E402
import events  # noqa: E402
import resources  # noqa: E402

login = earthscope_login.credentials_file()
if login.is_file():
    private = login.stat().st_mode & 0o077 == 0
    print("EarthScope login file: found" + ("" if private else "; other users can read it, run  chmod 600 ~/.earthscope_credentials"))
else:
    print("EarthScope login file: not found; downloads are then limited to 1 GiB per day, about one or two earthquakes")

MINUTE = "2025-06-01T00:00:00 2025-06-01T00:01:00"
CENTERS = (("EarthScope", earthscope_login.OPEN, "IU ANMO 00 BHZ"),
           ("SCEDC", "https://service.scedc.caltech.edu/fdsnws/dataselect/1/query", "CI GSC -- BHZ"),
           ("NCEDC", "https://service.ncedc.org/fdsnws/dataselect/1/query", "BK BKS 00 BHZ"))


def heartbeat(center):
    name, url, channel = center
    t = time.time()
    try:
        address, headers = earthscope_login.signed(url)
        reply = requests.post(address, data=f"{channel} {MINUTE}\n", headers=headers, timeout=15)
        ok = reply.status_code == 200 and len(reply.content) > 0
        how = " with the login" if headers and ok else ""
        return name, ok, f"one minute of {channel} in {time.time() - t:.1f} s{how}" if ok else f"HTTP {reply.status_code}"
    except requests.RequestException as error:
        return name, False, type(error).__name__


with ThreadPoolExecutor() as pool:
    for name, ok, text in pool.map(heartbeat, CENTERS):
        print(f"{name}: {'answers' if ok else 'does not answer now'} ({text})")
        good = good and (ok or name != "EarthScope")          # the run goes on without the other centers
try:
    found = events.recent()
    print(f"USGS: answers; {len(found)} earthquakes of M{events.settings.MIN_MAGNITUDE:g} and larger in the last "
          f"{events.settings.LOOKBACK_HOURS:g} h")
except Exception as error:  # noqa: BLE001
    good = False
    print(f"USGS: does not answer now ({type(error).__name__})")
ok, why = resources.room(events.settings.IMAGE_CPUS, events.settings.IMAGE_MEMORY_GB)
print("Limits: " + ("room for one set of images" if ok else why))
print("\nReady. Next: the cron line in README.md." if good else "\nNot ready: see the lines above.")
sys.exit(0 if good else 1)
