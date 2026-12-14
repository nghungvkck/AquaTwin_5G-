#!/usr/bin/env bash
set -m

receiver=${1:-http://127.0.0.1:18000}
scripts=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd) || exit 1
pids=()

stop_streams() {
    local pid
    for pid in "${pids[@]}"; do
        kill -TERM -- "-$pid" 2>/dev/null || true
    done
    wait
}

trap stop_streams EXIT
trap 'exit 130' INT
trap 'exit 143' TERM

python3 "$scripts/send.py" "$receiver" --interval 1 &
pids+=("$!")
python3 "$scripts/camera.py" "$receiver" --fps 10 &
pids+=("$!")
python3 "$scripts/gps.py" "$receiver" &
pids+=("$!")
python3 "$scripts/power.py" "$receiver" &
pids+=("$!")

wait -n "${pids[@]}"
