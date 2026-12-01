#!/bin/bash
set -euo pipefail
repo=$1
manifest=$2
worker=$3
cache=$4
results=$5
device=$6
event_id=$(sed -n "$((SLURM_ARRAY_TASK_ID + 1))p" "$manifest")
[[ $event_id =~ ^[A-Za-z0-9_-]+$ ]] || { echo "Invalid event ID at array index $SLURM_ARRAY_TASK_ID"; exit 2; }
export OMP_NUM_THREADS="$SLURM_CPUS_PER_TASK" OPENBLAS_NUM_THREADS="$SLURM_CPUS_PER_TASK" MKL_NUM_THREADS="$SLURM_CPUS_PER_TASK"
final="$results/$event_id"
mkdir -p "$results/.locks"
exec 9>"$results/.locks/$event_id"
flock -n 9 || { echo "Another task is processing $event_id"; exit 75; }
if [[ -f "$final/COMPLETE" ]]; then echo "Already completed $event_id"; exit 0; fi
if [[ -e "$final" ]]; then echo "Inspect the existing incomplete directory $final"; exit 1; fi
attempt=$(mktemp -d "$results/.${event_id}.attempt.XXXXXXXX")
echo "Running $event_id on $(hostname), device $device, attempt $attempt"
python3 "$repo/slurm/node_guard.py" "$worker" "$event_id" "$cache" "$attempt" "$device"
touch "$attempt/COMPLETE"
mv -T "$attempt" "$final"
