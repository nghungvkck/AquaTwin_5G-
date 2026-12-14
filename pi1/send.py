import argparse
import json
import math
import random
import time
from datetime import datetime, timezone
from pathlib import Path
from urllib.error import URLError
from urllib.request import Request, urlopen


def simulate_sample():
    ec = random.uniform(11.5, 12.5)
    return {
        "schema_version": 1,
        "device_id": "pi1",
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "simulated": True,
        "water_temp_c": round(random.uniform(27.8, 29.0), 2),
        "ph": round(random.uniform(7.4, 7.8), 2),
        "turbidity_ntu": round(random.uniform(12, 18), 1),
        "ec_ms_cm": round(ec, 2),
        "tds_mg_l_estimate": round(ec * 650),
        "salinity_practical_simulated": round(random.uniform(6.5, 7.5), 2),
        "air_humidity_pct": round(random.uniform(72, 83), 1),
        "air_temp_c": round(random.uniform(29, 32), 1),
    }


def send_sample(receiver, output):
    payload = json.dumps(simulate_sample())
    with output.open("a", encoding="utf-8") as log:
        log.write(payload + "\n")
    request = Request(
        receiver.rstrip("/") + "/api/measurements",
        data=payload.encode(),
        headers={"Content-Type": "application/json"},
    )
    with urlopen(request, timeout=5) as response:
        response.read()
    print(payload, flush=True)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("receiver", help="Receiver base URL")
    parser.add_argument("--interval", type=float, help="Seconds between sends")
    parser.add_argument("--output", type=Path, default=Path(__file__).with_name("measurements.jsonl"))
    args = parser.parse_args()

    if args.interval is None:
        send_sample(args.receiver, args.output)
        return
    if not math.isfinite(args.interval) or args.interval <= 0:
        parser.error("--interval must be a positive number")

    try:
        while True:
            try:
                send_sample(args.receiver, args.output)
            except (URLError, TimeoutError) as error:
                print(f"Send failed: {error}. Retrying in {args.interval:g}s.", flush=True)
            time.sleep(args.interval)
    except KeyboardInterrupt:
        print("\nStopped.")


if __name__ == "__main__":
    main()
