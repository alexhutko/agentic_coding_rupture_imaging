# Shared resource limits

[Plain text](USAGE_CAP.txt) · [PDF](pdfs/USAGE_CAP.pdf)

```text
# Local file to edit on the local host:
    /home/ahutko/RUPTURE_IMAGING/agentic_coding_rupture_imaging/USAGE_CAP.txt
# Project-wide limits shared by every event, method, worker and overlapping run.
# CPUs and RAM also share each host with all users. Leave 20% of the host free.
# If others consume 60 of 96 CPUs, at most about 16.8 CPUs remain for this project.
# Disk is limited by both the project cap and available filesystem/quota space.
# AI dollars and hours aggregate this project's usage. Divide budgets across hosts.
# Edit numbers in place. Blank = unset. GB is decimal. Checked locally each minute.
# Optional: AI_HOURS, AI_HOURS.medium.standard (any effort/speed), CPU_HOURS.
AI_USD=1000
CPUS=50
DISK_GB=600
RAM_GB=500
AI_HOURS=
CPU_HOURS=
```
