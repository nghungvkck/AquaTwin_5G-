import argparse
import json
import re
import subprocess
import time
from datetime import datetime, timezone
from pathlib import Path
from urllib.request import Request, urlopen


def read_value(path):
    try:
        return path.read_text().strip()
    except OSError:
        return None


def power_sample():
    batteries = []
    for supply in sorted(Path("/sys/class/power_supply").glob("*")):
        if read_value(supply / "type") != "Battery":
            continue
        capacity = read_value(supply / "capacity")
        capacity = int(capacity) if capacity and capacity.isdecimal() else None
        batteries.append({
            "name": supply.name,
            "capacity_pct": capacity if capacity is not None and capacity <= 100 else None,
            "status": read_value(supply / "status"),
        })
    flags = None
    try:
        output = subprocess.check_output(["vcgencmd", "get_throttled"], text=True,
                                         stderr=subprocess.DEVNULL, timeout=2)
        match = re.fullmatch(r"throttled=(0x[0-9a-fA-F]+)", output.strip())
        if match:
            flags = int(match[1], 16)
    except (OSError, subprocess.SubprocessError):
        pass
    return {
        "device_id": "pi1",
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "batteries": batteries,
        "undervoltage": None if flags is None else bool(flags & 1),
        "undervoltage_since_boot": None if flags is None else bool(flags & (1 << 16)),
    }


def main():
    parser = argparse.ArgumentParser(description="Log Raspberry Pi power telemetry every 10 seconds")
    parser.add_argument("receiver", help="Receiver base URL")
    endpoint = parser.parse_args().receiver.rstrip("/") + "/api/power"
    try:
        while True:
            started = time.monotonic()
            request = Request(endpoint, data=json.dumps(power_sample()).encode(),
                              headers={"Content-Type": "application/json"})
            try:
                with urlopen(request, timeout=3) as response:
                    response.read()
            except OSError as error:
                print(f"Power upload failed: {error}", flush=True)
            time.sleep(max(0, 10 - (time.monotonic() - started)))
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
