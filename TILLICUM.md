# Running backprojection on UW Tillicum

Tillicum is a computer cluster at the University of Washington. Use it to process many earthquakes at once when your own computer is busy. It will not make one earthquake faster than a good workstation.

- **The graphics processors (GPUs) are not used.** The programs run on ordinary processor cores. But Tillicum charges by GPU, and one GPU comes with up to eight cores.
- **Timing.** On the project's computer, the 51-station Kaikōura example took 157 s on one core and 88 s on four. Times on Tillicum have not been measured.

[Measurements](validation/timing/README.md) · [How Tillicum schedules and charges](https://hyak.uw.edu/docs/systems/tillicum/scheduling-jobs/)

## 1. Log in and make the project directory

Replace `UWNetID` with your UW login and `GROUP` with the storage group assigned to your project. You log in to a *login node*, which is for copying files and submitting jobs. The calculation itself runs on another machine, started by a program called Slurm. [UW access](https://hyak.uw.edu/docs/systems/tillicum/get-started/) · [UW storage](https://hyak.uw.edu/docs/systems/tillicum/storage/)

```sh
ssh UWNetID@tillicum.hyak.uw.edu
mkdir -p /gpfs/projects/GROUP/RUPTURE_IMAGING/data/backprojection
cd /gpfs/projects/GROUP/RUPTURE_IMAGING
git clone https://github.com/alexhutko/agentic_coding_rupture_imaging.git
cd agentic_coding_rupture_imaging
module load conda
conda create -y -n rupture-bp -c conda-forge python=3.12 obspy numpy scipy numba matplotlib pillow pyproj requests ffmpeg
conda run -n rupture-bp python codes/run_BP.py -h
```

## 2. Copy the prepared observations

Download the seismograms on your own computer first, then copy them. This way the data centers are asked only once. The example copies the Wenchuan earthquake. Run it on your own computer, inside your copy of this repository. The seismograms go into a folder next to the repository, where the program looks for them. [The catalog program](codes/run_catalog.py)

```sh
event=2008_05_12_M7.9_Wenchuan_usp000g650
rsync -a "../data/backprojection/$event/" "UWNetID@tillicum.hyak.uw.edu:/gpfs/projects/GROUP/RUPTURE_IMAGING/data/backprojection/$event/"
```

For the whole catalog, copy the other earthquake folders the same way. You do not need the figures, passwords or log files. Some Tillicum storage is erased after a fixed time, so copy your results back before then. [UW storage](https://hyak.uw.edu/docs/systems/tillicum/storage/)

## 3. Submit a single earthquake

On Tillicum, inside your copy of the repository, save these lines as `reference.slurm`. The job asks for one GPU, because that is how Tillicum gives out cores, and uses four of its cores. You can log out while the job waits. [UW batch jobs](https://hyak.uw.edu/docs/systems/tillicum/scheduling-jobs/)

```sh
#!/bin/bash -l
#SBATCH --job-name=wenchuan-bp
#SBATCH --partition=gpu-h200
#SBATCH --qos=normal
#SBATCH --gres=gpu:1
#SBATCH --cpus-per-task=4
#SBATCH --mem=32G
#SBATCH --time=03:00:00
#SBATCH --output=bp-%j.log
set -eu
cd "$SLURM_SUBMIT_DIR"
module load conda
export OPENBLAS_NUM_THREADS=1
export NUMBA_NUM_THREADS="$SLURM_CPUS_PER_TASK"
export OMP_NUM_THREADS="$SLURM_CPUS_PER_TASK"
conda run --no-capture-output -n rupture-bp python -u codes/run_catalog.py \
  --stage backprojection --set reference --event Wenchuan --workers 1 \
  --cpus-per-event "$SLURM_CPUS_PER_TASK"
```

```sh
sbatch reference.slurm
squeue -u "$USER"
```

`sbatch` prints a job number. Use it in place of `12345` below. When the job is done, compare the station table and the peak-power curve with the same earthquake on your own computer. They should agree. [UW Python environments](https://hyak.uw.edu/docs/guides/software/conda-python/)

```sh
sacct -j 12345 --format=JobID,State,Elapsed,AllocCPUS,MaxRSS
cat bp-12345.log
ls ../results/backprojection
```

## 4. Submit the remaining catalog

When the single earthquake looks right, change the job name, ask for more time, and replace the last command with the one below. It gives each earthquake one core and runs as many at once as the job has cores. Earthquakes that are already done are skipped. If an earthquake has no downloaded data, the progress reports say so. The time depends on the number of stations, the magnitude and the length of the record. Use a first small batch to estimate the time and memory you need.

```sh
export NUMBA_NUM_THREADS=1
export OMP_NUM_THREADS=1
conda run --no-capture-output -n rupture-bp python -u codes/run_catalog.py \
  --stage backprojection --set production --workers "$SLURM_CPUS_PER_TASK" --cpus-per-event 1
```

Tillicum keeps the job within what it asked for. On your own computer, the programs share the machine with other users. It is simplest to run the catalog on one computer at a time. If you use both, divide the limits on cores, memory and disk between them. `hyakusage` shows how much you have used. [Project limits](USAGE_CAP.txt) · [Tillicum usage](https://hyak.uw.edu/docs/systems/tillicum/scheduling-jobs/)
