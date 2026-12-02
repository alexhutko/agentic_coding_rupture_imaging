# Tillicum and Slurm

Development is currently running on local CPUs. The previous catalog scripts were withdrawn. A verified reference supplies the input format, resource estimates and expected outputs that a future Tillicum catalog job must reproduce. The published EarthScope program is CPU-based. A GPU reservation gives it no automatic GPU implementation.

On Tillicum, the login node is for staging and submitting work. A Slurm job requests a compute node. `sbatch JOBFILE` submits the job and prints an ID. `squeue -u "$USER"` displays pending and running jobs. `sacct -j JOBID` shows its eventual state and resource use. A development job should first replay a staged reference with the same scientific settings and archived input checksums. The Linux resource wrapper in this repository is for the local systemd host. Tillicum enforces the CPU, memory and wall-time allocation through Slurm.

The project has no validated replacement catalog submission script or GPU timings at this stage. Preserve the approved whole-project caps across local and remote jobs. The prior guide, estimates and submitter describe the withdrawn implementation. [Historical guide](https://github.com/alexhutko/agentic_coding_rupture_imaging/blob/75888dd3bc51/TILLICUM.md) · [UW Research Computing](https://hyak.uw.edu/)

Measured one- and four-CPU scan performance on the reference host is now available for Palu and Wenchuan. Four workers accelerated these scans by 2.35× and 4.09× respectively. These CPU measurements do not establish a Tillicum or GPU speedup. [Timings and stage boundaries](validation/fine-grid/README.md)
