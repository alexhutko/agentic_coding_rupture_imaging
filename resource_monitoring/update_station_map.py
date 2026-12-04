"""Refresh the previous UTC day's waveform map and publish only a verified result."""
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import time
from datetime import datetime, timedelta, timezone

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from resource_monitoring.common import PROJECT, REPO, STATE, lock
from resource_monitoring.publish_catalog import git_release

def update():
    target = (datetime.now(timezone.utc).date()-timedelta(days=1)).isoformat()
    public = REPO/"guides/figures"
    roster = public/"available_stations.tsv"
    with lock(STATE/"station-map-update.lock"):
        if roster.is_file():
            with roster.open() as stream:
                next(stream,None)
                if next(stream,"").startswith(target+"\t"):
                    return
        attempt = STATE/"daily-station-map-attempt"
        if attempt.exists() and time.time()-attempt.stat().st_mtime<3600:
            return
        attempt.touch(mode=0o600)
        with tempfile.TemporaryDirectory(dir=STATE) as tmp:
            env = dict(os.environ,OPENBLAS_NUM_THREADS="1",OMP_NUM_THREADS="1",NUMBA_NUM_THREADS="1")
            cmd = ["nice","-n","10",sys.executable,str(REPO/"resource_monitoring/resources.py"),
                   "--wait","--cpus","1","--ram-gb","2","--",str(STATE/"science-env/bin/python"),
                   str(REPO/"codes/plot_available_stations.py"),"--cache",str(PROJECT/"data/restart/fdsn"),"--out",tmp]
            subprocess.run(cmd,cwd=REPO,check=True,env=env)
            paths = []
            for ext in ("png","pdf","tsv"):
                dest=public/f"available_stations.{ext}"
                shutil.copyfile(Path(tmp)/dest.name,dest.with_suffix(".new"))
                dest.with_suffix(".new").replace(dest)
                paths.append(str(dest.relative_to(REPO)))
            git_release(paths,"Refresh previous-day broadband waveform map")

if __name__=="__main__":
    update()
