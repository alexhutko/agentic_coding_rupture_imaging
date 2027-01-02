# Rupture imaging: operational version

Looks at the USGS earthquake list every minute. For each earthquake of **M7.0 and larger** it downloads the seismograms and makes images of where and when the earthquake radiated P waves, and how large it was. No one needs to start anything.

| Method | What it shows | Guide |
|---|---|---|
| Backprojection (BP), also with its smearing removed | Where coherent P waves came from, second by second (Ishii and others, 2005; Koper and others, 2012) | [BP](https://github.com/alexhutko/agentic_coding_rupture_imaging/blob/main/guides/backprojection.md) · [smearing removed](https://github.com/alexhutko/agentic_coding_rupture_imaging/blob/main/guides/deconvolution.md) |
| MUSIC | The same, from the phase differences between stations (Schmidt, 1986; Meng and others, 2011) | [MUSIC](https://github.com/alexhutko/agentic_coding_rupture_imaging/blob/main/guides/music.md) |
| Compressive sensing (CS) | A few compact sources that explain the P-wave spectra (Yao and others, 2011; Yin and others, 2018) | [CS](https://github.com/alexhutko/agentic_coding_rupture_imaging/blob/main/guides/compressive-sensing.md) |
| W phase | Mw and one moment tensor, from long-period waves (Kanamori and Rivera, 2008; Duputel and others, 2012) | [W phase](https://github.com/alexhutko/agentic_coding_rupture_imaging/blob/main/guides/wphase.md) |
| Several moment tensors (multi-CMT), M7.5 and larger | When and where moment was released (after Tsai and others, 2005) | [Multi-CMT](https://github.com/alexhutko/agentic_coding_rupture_imaging/blob/main/guides/multi-cmt.md) |

[Full references, and how each was used](REFERENCES.md) · [Development version, tests and 401 past earthquakes](https://github.com/alexhutko/agentic_coding_rupture_imaging)

**The methods are still in development.** The results are automatic and nobody has reviewed them.

AI wrote the programs and these pages, directed by Alex Hutko. All seismograms are public.

## When is each result ready?

| Result | Waits for | Ready after the origin time |
|---|---|---:|
| BP, MUSIC and CS | P waves at 90° (13 min), the rupture, and 5 min for the records to reach the data centers | **about 30 min** at M7.0–7.9, **41 min** at M8 and larger |
| First W phase | 30 min of records | **35 min** |
| W phase | 45 min of records | **50 min** |
| Multi-CMT, M7.5 and larger | 90 min of records | **97 min** |
| Images again | 3 h, and only if USGS moved the epicenter or depth by more than 25 km, the time by more than 5 s, or the magnitude by 0.2 or more | **about 3¼ h** |

*Middle values from the development version: measured downloads of 39 earthquakes and measured computing times of 15, added to the waiting times. [Every step, by magnitude](https://github.com/alexhutko/agentic_coding_rupture_imaging/blob/main/validation/timing/after-origin.md)*

*The number of stations matters more than the magnitude: computing took 16 min with 12 processor cores for the M7.7 Panama earthquake of 2026-10-09 (4,289 stations), so those images would be ready after about 40 min. The times have not been observed on a live earthquake yet.*

## Install

Needs Linux, Python 3.11 to 3.13, git, gfortran, FFmpeg, and about 3 GB of disk plus about 1 GB for each earthquake. Most of the setup time goes into the long-period Green's functions, which are computed once.

```sh
git clone -b operational --single-branch https://github.com/alexhutko/agentic_coding_rupture_imaging.git rupture_imaging
cd rupture_imaging
bash tools/setup.sh                    # 7 minutes on 24 processors, half an hour on 4
env/bin/python tools/check.py          # must end with "Ready"
```

**EarthScope login.** The user must add their own. Get it at [earthscope.org/user](https://www.earthscope.org/user) ("Credentials", "CREATE FDSNWS CREDENTIALS"), save it as two lines in `~/.earthscope_credentials`, and run `chmod 600 ~/.earthscope_credentials`:

```
username=...
password=...
```

Without it EarthScope allows 1 GiB per day, enough for one or two earthquakes. The programs never print or store the login.

**Start it.** Run `crontab -e` and add this line, with the folder where the repository was cloned:

```
* * * * * /path/to/rupture_imaging/cron/run_trigger.sh
```

## Use

| To do this | Do this |
|---|---|
| See the results | Open `results/index.html` in a browser, or let a web server show the `results` folder |
| See what it would do now | `env/bin/python operations/trigger.py --dry-run` |
| Process a past earthquake | `env/bin/python operations/trigger.py --event us6000uee5` |
| Repeat one step by hand | `env/bin/python operations/run_stage.py us6000uee5 images` |
| See messages | `logs/trigger.log`, and `logs/<id>_<step>.log` for each step |
| Limit processors, memory and disk | Edit [USAGE_CAP.txt](USAGE_CAP.txt) at any time |
| Change an option | Write `NAME=value` in a new file `site_settings.txt`; git leaves it alone |
| Stop it | Remove the line from `crontab -e` |
| Update | `git pull`, then `bash tools/setup.sh` |

The options most likely to change; [operations/settings.py](operations/settings.py) has all of them:

| Option | Default | Meaning |
|---|---|---|
| `MIN_MAGNITUDE` | 7.0 | Smallest earthquake. Smaller ones run, but the methods were not tested on them |
| `MULTI_CMT_MIN_MAGNITUDE` | 7.5 | Below it, long-period waves seldom separate several sources |
| `MOVIES` | yes | `no` saves time and disk |
| `CORRECTIONS` | none | `auto` also downloads nearby earthquakes to correct P travel times; slower, and seldom usable soon after a mainshock |
| `IMAGE_CPUS` | 8 | Processor cores for the images |
| `KEEP_DATA_DAYS` | 30 | Then the seismograms are deleted. Results stay |

## What to know

- **One check every minute, and no duplicates.** Each step is done once. A step that fails is tried again 10, 20, 40, 80 and 160 minutes later, then left. Several steps or earthquakes run side by side if there is room.
- **When a data center is down.** Each page says how many stations were wanted, sent P waves, had no data, or got no answer. If more than 10% got no answer, the images are made again half an hour later; only the missing stations are asked for.
- **Poor arrays are left out.** Every array gets a grade from A to D ([how](https://github.com/alexhutko/agentic_coding_rupture_imaging/blob/main/guides/grades.md)). Grade D is not shown; `images/array_grades.tsv` gives the reasons.
- **Late stations.** Most data centers have the records within 5 minutes. EPOS-France needs about 36, so its stations are usually missing.
- **Busy data centers.** Requests start at least 0.1 s apart, at most 3 at a time per center. A center that answers "too many requests" is not asked again in that run.
- **The computer.** 20% of it always stays free for other users. A step waits when there is no room.
- **Nothing is sent anywhere.** Results stay in the `results` folder.

## Folders

| Folder | Holds |
|---|---|
| `operations/` | The cron program, the steps of one earthquake, options, results pages |
| `codes/` | The imaging programs, as in the development version. Three small changes: the EarthScope login, place names of new earthquakes, a missing folder on a new computer |
| `catalog/`, `validation/`, `guides/`, `map_data/`, `examples/` | Tables the programs read: station lists, names, reference solutions, coastlines |
| `tools/`, `cron/` | Setup, check, and the script that cron starts |
