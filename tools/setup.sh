#!/bin/bash
# One-time setup, run from the cloned folder:   bash tools/setup.sh
#
# Makes, inside this folder:
#   env/                          Python environment with the packages of requirements.txt
#   external/fomosto-qssp2017/    source of QSSP (R. Wang), which computes the long-period Green's functions
#   data/greens/                  QSSP compiled, and its Green's functions for 74 source depths (1.3 GB)
#
# Needs Python 3.11 to 3.13, git, gfortran and FFmpeg (for the movies), and about 3 GB of disk, plus about
# 1 GB for each earthquake. Can be run again: it keeps what is finished.
# Time: 1 minute for the programs, then the Green's functions: 6 minutes on 24 processors, half an hour on 4.
# Another Python:   PYTHON=/path/to/python3.13 bash tools/setup.sh
set -euo pipefail
cd "$(dirname "$0")/.."
PYTHON="${PYTHON:-python3}"
for program in git gfortran ffmpeg; do
    command -v $program > /dev/null || { echo "stopped: $program is not installed on this computer"; exit 1; }
done
"$PYTHON" -c 'import sys; sys.exit(not (3, 11) <= sys.version_info[:2] <= (3, 13))' || {
    echo "stopped: $("$PYTHON" --version); Python 3.11 to 3.13 is needed: PYTHON=/path/to/python3"; exit 1; }

echo "1/2 Python packages in env/"
if [ ! -x env/bin/python ]; then
    "$PYTHON" -m venv env 2>/dev/null || {          # Debian without python3-venv: add pip afterwards
        rm -rf env
        "$PYTHON" -m venv --without-pip env
        "$PYTHON" -m pip --python env/bin/python install -q pip
    }
fi
env/bin/python -m pip install -q -r requirements.txt

echo "2/2 QSSP (github.com/pyrocko/fomosto-qssp2017) and its Green's functions"
OMP_NUM_THREADS=1 nice env/bin/python -W ignore tools/make_greens.py
echo "Setup finished. Now check it:   env/bin/python tools/check.py"
