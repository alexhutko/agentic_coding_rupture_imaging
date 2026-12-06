# Running backprojection on UW Tillicum

The present beam calculation uses compiled CPU threads. One H200 GPU and ten H200 GPUs both leave the beam calculation on the CPUs. On the local host the complete 51-station Kaikōura calculation took 157 s on one CPU and 88 s on four. An isolated short scan saved only 1.01 s. No elapsed-time comparison has been measured on Tillicum. Its potential benefit for this code is running independent earthquakes at once when local CPUs are occupied. Tillicum bills by allocated GPU-unit hours. A full H200 unit includes up to eight CPUs. [Complete measurements](validation/timing/README.md) · [UW scheduling and usage](https://hyak.uw.edu/docs/systems/tillicum/scheduling-jobs/)

## 1. Log in and make the project directory

Replace `UWNetID` with your UW login and `GROUP` with the storage group assigned to your project. Use the login node to copy files and submit jobs. Slurm runs the calculation on a compute node after the allocation starts. [UW access](https://hyak.uw.edu/docs/systems/tillicum/get-started/) · [UW storage](https://hyak.uw.edu/docs/systems/tillicum/storage/)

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

Issue the following command from the local machine containing the project, from inside its checkout. This preserves one shared, paced path to the public archives. The catalog runner expects the observation directory beside the checkout and looks for an acquisition receipt for each event. Start with one completed reference. The example uses Wenchuan. [Acquisition and imaging program](codes/run_catalog.py)

```sh
event=2008_05_12_M7.9_Wenchuan_usp000g650
rsync -a "../data/backprojection/$event/" "UWNetID@tillicum.hyak.uw.edu:/gpfs/projects/GROUP/RUPTURE_IMAGING/data/backprojection/$event/"
```

For a catalog run, stage the other prepared event directories the same way. Published figures, site credentials, the local reporting directory and API logs are unnecessary for calculation. Keep results in project storage, or transfer them back from scrubbed storage before its published purge deadline. [UW storage](https://hyak.uw.edu/docs/systems/tillicum/storage/)

## 3. Submit a single earthquake

On Tillicum, from inside the checkout, save these lines as `reference.slurm`. The job requests one H200 allocation for its associated CPUs. The program uses four of them. With the normal queue a waiting job can start after you log out. [UW batch jobs](https://hyak.uw.edu/docs/systems/tillicum/scheduling-jobs/)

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

The number returned by `sbatch` is the job ID. Substitute it for `12345` below. The log records the processing steps. The results directory contains the event maps, stations, seismograms, beam power, point-source response and movies. Compare the station table and peak-power time series against the local run from the same staged observations. [UW Python environments](https://hyak.uw.edu/docs/guides/software/conda-python/)

```sh
sacct -j 12345 --format=JobID,State,Elapsed,AllocCPUS,MaxRSS
cat bp-12345.log
ls ../results/backprojection
```

## 4. Submit the remaining catalog

After the reference comparisons, change the job name and give the job adequate time. In the example above replace the last command with the one below. It assigns one CPU to each earthquake and uses as many simultaneous workers as the allocation permits. The scheduler avoids repeating an imaged event whose source signature and observation receipt match. Missing acquisition receipts appear in the progress reports. The time needed depends strongly on station count, magnitude, map extent and output length. Use the first batch to estimate a suitable time limit and memory reservation.

```sh
export NUMBA_NUM_THREADS=1
export OMP_NUM_THREADS=1
conda run --no-capture-output -n rupture-bp python -u codes/run_catalog.py \
  --stage backprojection --set production --workers "$SLURM_CPUS_PER_TASK" --cpus-per-event 1
```

Slurm enforces this allocation on Tillicum. resource limits on the local host account for all users. Before running on both systems, divide the project-wide CPU, memory and disk allowances between them, allow for both copies of the observations, and retain the requested host headroom. The simpler arrangement is to run the catalog on one host at a time. Check allocation use with `hyakusage`. [Project limits](USAGE_CAP.txt) · [UW usage and scheduling](https://hyak.uw.edu/docs/systems/tillicum/scheduling-jobs/)
