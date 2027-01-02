"""Every option of the operational trigger, with its default, in one place.

To change one on a production computer, write  NAME=value  in site_settings.txt in this folder (one per
line; git ignores that file, so updating the programs keeps it).

Everything stays inside the cloned folder:

    env/                     Python environment                        } made by
    external/, data/greens/  QSSP and its Green's functions            } tools/setup.sh
    data/events/<id>/        records and working files of one earthquake, deleted after KEEP_DATA_DAYS
    data/restart/fdsn/       the data centers' answers as received, deleted after KEEP_DATA_DAYS
    results/<id>/            figures, movies and tables of one earthquake, and index.html
    results/index.html       all earthquakes
    logs/, .status/          messages, and which step is done for which earthquake
"""
import os
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]


def _site_settings():
    found, path = {}, REPO / "site_settings.txt"
    if path.is_file():
        for line in path.read_text().splitlines():
            name, equals, value = line.partition("=")
            if equals and not line.lstrip().startswith("#"):
                found[name.strip()] = value.strip()
    return found


_SITE = _site_settings()


def _get(name, default, kind=str):
    value = os.environ.get("RI_" + name) or _SITE.get(name)
    if value is None or value == "":
        return default
    if kind is bool:
        return value.lower() in ("1", "true", "yes")
    return kind(value)


# ---- Which earthquakes ---------------------------------------------------------------------------
# The methods were tested on earthquakes of M7.0 and larger. Smaller ones run, but are not tested.
MIN_MAGNITUDE = _get("MIN_MAGNITUDE", 7.0, float)
# Long-period waves seldom separate several sources below M7.5; there the W phase says as much.
MULTI_CMT_MIN_MAGNITUDE = _get("MULTI_CMT_MIN_MAGNITUDE", 7.5, float)
LOOKBACK_HOURS = _get("LOOKBACK_HOURS", 24.0, float)          # earthquakes of the last day (at most 168)

# ---- When each step starts -------------------------------------------------------------------------
# Every step waits for its waves, plus this long for the records to reach the data centers. Most centers
# need under 5 minutes; EPOS-France needs about 36, so its stations are usually missing.
DATA_DELAY_MINUTES = _get("DATA_DELAY_MINUTES", 5.0, float)
# After this many hours the images are made again if USGS changed the location, depth, time or magnitude.
FINAL_IMAGES_HOURS = _get("FINAL_IMAGES_HOURS", 3.0, float)
# They are also made again, 30 min after the first ones, if more than this share of the stations got no answer
# because a data center failed.
REPEAT_IF_UNANSWERED = _get("REPEAT_IF_UNANSWERED", 0.10, float)
CHANGED_KM = _get("CHANGED_KM", 25.0, float)                  # epicenter, and also depth
CHANGED_S = _get("CHANGED_S", 5.0, float)                     # origin time
CHANGED_MAGNITUDE = _get("CHANGED_MAGNITUDE", 0.2, float)

# A step that fails is tried again 10, 20, 40, 80 and 160 min later, because a data center can be down for hours.
MAX_ATTEMPTS = _get("MAX_ATTEMPTS", 6, int)
RETRY_MINUTES = _get("RETRY_MINUTES", 10.0, float)            # the first pause; each later one is twice as long

# ---- How the images are made ------------------------------------------------------------------------
MOVIES = _get("MOVIES", True, bool)
# none: ordinary iasp91 P times. auto: also download and test nearby earthquakes as travel-time
# calibration; slower, and seldom usable within hours of a mainshock.
CORRECTIONS = _get("CORRECTIONS", "none")
OFFLINE = _get("OFFLINE", False, bool)                        # True: no downloads, only records already on disk

# ---- Computer use -----------------------------------------------------------------------------------
IMAGE_CPUS = _get("IMAGE_CPUS", 8, int)                       # processor cores for BP, MUSIC and CS
IMAGE_MEMORY_GB = _get("IMAGE_MEMORY_GB", 24.0, float)        # for the check whether there is room
LONG_PERIOD_CPUS = _get("LONG_PERIOD_CPUS", 3, int)           # W phase (uses 1) and multi-CMT
LONG_PERIOD_MEMORY_GB = _get("LONG_PERIOD_MEMORY_GB", 6.0, float)
STEP_TIME_LIMIT_HOURS = _get("STEP_TIME_LIMIT_HOURS", 4.0, float)    # a step that hangs is stopped
KEEP_DATA_DAYS = _get("KEEP_DATA_DAYS", 30.0, float)          # then records are deleted; results stay

DATA_DIR = REPO / "data"
RESULTS_DIR = Path(_get("RESULTS_DIR", str(REPO / "results")))
STATUS_DIR = REPO / ".status"
USAGE_CAP = REPO / "USAGE_CAP.txt"
