# Run the earthquake catalog on UW Tillicum

Tillicum can distribute independent earthquakes across Slurm jobs. A GPU helps only after a method has a validated GPU implementation. The repository currently includes the submission and resource-checking tools. The scientific event worker, waveform cache and catalog manifest are still pending. No cluster jobs have been submitted or timed for this project.

## Is Tillicum likely to save time?

Astra runs remotely. Tillicum can shorten a local test that the model is waiting for. It cannot speed up Astra inference, EarthScope request limits or scientific review. For implementation, use the local CPUs until profiling points to a substantial numerical bottleneck.

| Method | What to benchmark on one H200 |
|---|---|
| Backprojection | Batched shifts and stacks across time, stations and grid points. Include travel times, ARFs, figures and movies in the event clock. |
| MUSIC | Batched covariance matrices, eigensolves and grid searches. Small matrices and host-to-GPU copies can dominate. |
| Compressive sensing | Repeated forward and adjoint matrix operations. Check convergence and compare recovered bursts with the CPU solution. |
| Multi-CMT | Batches of candidate subevents and Green’s-function evaluations. Serial searches and Green’s-function I/O can dominate. |

The local estimate assumes six simultaneous four-core event jobs. If an H200 completes a whole event three times faster than one such job, one GPU has half the throughput of the six local jobs. Ten concurrent one-GPU jobs have up to five times their throughput. Ten independent earthquakes can use GPUs across multiple nodes without multi-GPU software for one earthquake.

**Illustration for 392 cached events.** Assume 60 minutes per four-core CPU job and 20 minutes per GPU job, including normal event outputs. These are hypothetical times.

| Where | Elapsed with a full queue of equal-duration events | GPU-hours | UW compute charge |
|---|---:|---:|---:|
| Local, six workers | about 66 h | 0 | existing machine |
| Tillicum, one H200 | about 131 h | 131 | about $118 |
| Tillicum, ten H200s | about 13 h 20 min | 131 | about $118 |

Budget queue delay, data transfer, serial downloads, retries and final packaging separately. For an empirical forecast, time three representative events with the same inputs and outputs, including a long rupture. Record GPU utilization, CPU time, memory and elapsed time. Compare the combined GPU event times divided by feasible concurrency against the six-worker local estimate. CPU-only Slurm arrays may already provide a throughput gain if more CPU slots are available.

UW lists eight full H200s per node, 141 GB of device memory per H200, up to 8 CPUs and about 200 GB of host RAM per full GPU. The normal full-H200 rate is $0.90 per allocated GPU-hour. Ten full GPUs cost $9 per elapsed hour while all ten are allocated. UW's November update announced free CPU-only jobs through the end of 2026, with a new rate in 2027. Check the submission estimate and the current rate. UW compute charges and the OpenAI API budget are separate. [UW scheduling and rates](https://hyak.uw.edu/docs/systems/tillicum/scheduling-jobs/) · [November CPU-only policy](https://hyak.uw.edu/blog/2026-november-maintenance/)

## 1. Connect and choose storage

Obtain Tillicum access and your lab's project allocation. From your workstation run the command below with your UW NetID, then complete Duo. The **login node** is where you transfer files, submit jobs and inspect their status. Slurm assigns a **compute node** to execute each job. [UW first-login guide](https://hyak.uw.edu/docs/systems/tillicum/get-started/)

```bash
ssh YOUR_NETID@tillicum.hyak.uw.edu
hyakusage
hyakstorage -g
sinfo
```

On the login node, replace YOUR_GROUP with the project directory assigned by UW. In the examples, replace YOUR_NETID and YOUR_GROUP wherever they appear.

```bash
export RUPTURE_WORK=/gpfs/projects/YOUR_GROUP/$USER/rupture
mkdir -p "$RUPTURE_WORK"/{repo,cache,results,manifests}
```

Home has a small quota. Use project storage for the repository, retained waveforms and results. Check actual project space before staging the typical 265 GiB peak. Temporary scrubbed storage is subject to purging and needs an external copy of retained products. [UW storage and quotas](https://hyak.uw.edu/docs/systems/tillicum/storage/)

## 2. Transfer the checkout and stage waveforms

From a second terminal **on your workstation** copy the current checkout. Use the same fully expanded project path you selected above.

```bash
rsync -av --exclude='.git/' --exclude='.status' --exclude='__pycache__/' \
  ~/DATA/RUPTURE_IMAGING/agentic_coding_rupture_imaging/ \
  YOUR_NETID@tillicum.hyak.uw.edu:/gpfs/projects/YOUR_GROUP/YOUR_NETID/rupture/repo/
```

After the CPU project has produced its cache and manifest, transfer them once with rsync or Globus. Use EarthScope FedCatalog and EIDA routing to discover providers. Stage bulk downloads through a single host using the shared downloader, with 0.05 s before every request, 200 selection rows per metadata or waveform batch and a known one-minute waveform probe on unexpected empty responses. Only an empty waveform control starts the 330 s cooldown. Every array task can read the same cache. A GPU reservation charges for time spent waiting on remote data. Keep project limits synchronized with the monitoring host before each submission.

## 3. Prepare one event

On the login node, return to the work directory. The manifest is a plain text file with one unique event ID per line, with no header or blank lines. Keep the manifest used by a submitted job unchanged until the array finishes.

```bash
cd "$RUPTURE_WORK"
wc -l manifests/events.txt
head -n 1 manifests/events.txt > manifests/pilot.txt
```

The eventual executable worker must accept four positional arguments: event ID, staged cache directory, attempt output directory, and device (`cpu` or `gpu`). It must initialize the scientific environment, run the validated methods, write results inside the supplied attempt directory, and return zero only for a completed or documented scientific outcome. A GPU request must verify that its numerical backend really selected a GPU. In the commands below, `$RUPTURE_WORK/event-worker` means that executable. A fresh clone still needs the scientific implementation.

When the project supplies its validated Conda environment file, load Conda on Tillicum and install the environment in project storage. The worker should activate that same environment inside every batch job. For example, with a released environment file named `environment.yml`:

```bash
module load conda
conda env create --prefix "$RUPTURE_WORK/env" --file "$RUPTURE_WORK/repo/environment.yml"
conda activate "$RUPTURE_WORK/env"
```

[UW Python environment guide](https://hyak.uw.edu/docs/guides/software/conda-python/)

To learn Slurm before the worker is available, a small CPU-only job can print its hostname. Run it only when you want to submit a real cluster job. Save the job ID printed by `sbatch`.

```bash
sbatch --qos=normal --ntasks=1 --cpus-per-task=1 --mem=1G --time=00:05:00 --wrap='hostname'
squeue -u "$USER"
```

For a scientific pilot, use the submission helper below. Its default action only prints the request. Check the manifest, worker, cache and resource summary. Append `--submit` to actually send the job to Slurm. A submitted array prints its numeric job ID after the preview.

```bash
cd "$RUPTURE_WORK"
python3 repo/slurm/submit_catalog.py manifests/pilot.txt ./event-worker cache results/pilot-cpu \
  --device cpu --workers 1 --cpus 4 --ram-gib 12
```

Once a GPU backend is ready and a GPU run is authorized, repeat with `--device gpu` and `results/pilot-gpu`. Compare timings and scientific results. Issue `nvidia-smi` inside the allocated compute job to confirm the GPU model; GPU visibility alone does not establish acceleration.

## 4. Submit the catalog within the shared RAM limit

Budget CPU and RAM across all users on each node. The node guard checks Slurm reservations and host load before starting, then samples total CPU and available RAM while the worker runs. A one-percentage-point cushion allows for changes between samples. Sudden allocations by other users can cross a limit between checks.

Slurm **job arrays** run copies of a job with different indices. Each array task here processes one event and requests one GPU in GPU mode. A limit such as `%10` permits up to ten tasks in that array at once. Slurm decides which nodes they use. Ten full H200s span at least two nodes. [Slurm job arrays](https://slurm.schedmd.com/job_array.html)

Start from the pilot's peak memory, add headroom for large events and set `--ram-gib` accordingly. The project cap uses decimal GB, whereas a Slurm `G` request uses GiB. For example, ten tasks at 12 GiB reserve about 129 GB. Ten at 24 GiB would reserve about 258 GB. A 200 GB project cap allows only seven 24-GiB tasks before any other project work. The helper reduces the requested concurrency if needed.

Before each submission, use `squeue -u "$USER"` and check with the local operator for overlapping work. Enter the RAM and CPUs already promised to other project jobs with `--other-ram-gb` and `--other-cpus`. Slurm array throttles apply per array. The helper cannot see remote or future submissions from other terminals. Run a single project array at a time if outstanding reservations are unknown.

```bash
python3 repo/slurm/submit_catalog.py manifests/events.txt ./event-worker cache results/catalog-cpu \
  --device cpu --workers 6 --cpus 4 --ram-gib 12
python3 repo/slurm/submit_catalog.py manifests/events.txt ./event-worker cache results/catalog-gpu \
  --device gpu --workers 10 --cpus 4 --ram-gib 12
```

Choose one command, account for existing reservations, and append `--submit` when ready. Use `--workers 1` for a single GPU. Choose `--time HH:MM:SS` from pilot timing with margin. Full H200 jobs here explicitly request `gpu-h200`, normal QoS and one GPU per event. CPU jobs request CPUs and RAM without a GPU. The job checks Slurm's aggregate node memory reservations and current host headroom, then watches host RAM during execution. It yields the event when the host crosses 80%. Other users can allocate memory between samples. A strict machine-wide guarantee requires a scheduler or administrator policy covering all users.

## 5. Monitor, diagnose and retrieve results

Replace 12345 with your array ID. `PD` means waiting, `R` means running and `COMPLETED` means the process exited successfully. `sacct` includes finished jobs. Its MaxRSS is a per-step/task figure and can miss short-lived or multi-process peaks. Check the worker's aggregate memory measurements too. [UW job monitoring](https://hyak.uw.edu/docs/systems/tillicum/scheduling-jobs/) · [Slurm accounting](https://slurm.schedmd.com/sacct.html)

```bash
squeue -u "$USER"
sacct -j 12345 --format=JobID,State,ExitCode,Elapsed,TotalCPU,AllocTRES,MaxRSS
tail -n 40 results/catalog-gpu/logs/12345_0.out
hyakusage
```

To cancel your array, run `scancel 12345`. To cancel one task, use its array ID such as `scancel 12345_7`. A completed event has a `COMPLETE` marker under its own result directory. Failed and interrupted attempts retain a hidden attempt directory for diagnosis. For an out-of-memory or headroom failure, reduce concurrency or revise the per-task reservation and rerun only the failed event IDs. Use the same result root when resuming and a separate root for CPU/GPU comparisons or changed method settings.

From your workstation retrieve the results and logs, then verify the expected event IDs, failure reasons, figures, animations and the final archive before releasing working storage.

```bash
rsync -av YOUR_NETID@tillicum.hyak.uw.edu:/gpfs/projects/YOUR_GROUP/YOUR_NETID/rupture/results/ \
  ~/DATA/RUPTURE_IMAGING/results/tillicum/
```
