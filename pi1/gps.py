import argparse
import json
import math
import time
from datetime import datetime, timezone
from urllib.request import Request, urlopen


def sample(elapsed, pond):
    angle = elapsed * math.tau / 180 + .24 * math.sin(elapsed * math.tau / 73)
    latitude = sum(point["lat"] for point in pond) / len(pond)
    longitude = sum(point["lon"] for point in pond) / len(pond)
    east, north = math.cos(angle), math.sin(angle)
    offsets = [(point["lon"] - longitude, point["lat"] - latitude) for point in pond]
    # Intersect the outward ray with each edge and stop short of the first crossing.
    crossings = []
    for (x, y), (next_x, next_y) in zip(offsets, offsets[1:] + offsets[:1]):
        dx, dy = next_x - x, next_y - y
        determinant = east * dy - north * dx
        if abs(determinant) < 1e-12:
            continue
        distance = (x * dy - y * dx) / determinant
        fraction = (x * north - y * east) / determinant
        if distance > 0 and 0 <= fraction <= 1:
            crossings.append(distance)
    # Different periods keep consecutive laps from tracing the same line.
    fraction_of_radius = (
        .60 + .17 * math.sin(elapsed * math.tau / 113)
        + .08 * math.sin(elapsed * math.tau / 47)
    )
    radius = fraction_of_radius * min(crossings)
    return {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "device_id": "pi1",
        "lat": latitude + radius * north,
        "lon": longitude + radius * east,
        "simulated": True,
    }


def main():
    parser = argparse.ArgumentParser(description="Send one simulated GPS fix per second")
    parser.add_argument("receiver", help="Receiver base URL")
    args = parser.parse_args()
    endpoint = args.receiver.rstrip("/") + "/api/gps"
    start = time.monotonic()
    pond = None
    try:
        while True:
            tick = time.monotonic()
            try:
                if pond is None:
                    with urlopen(endpoint + "/pond", timeout=2) as response:
                        pond = json.load(response)
                request = Request(endpoint, data=json.dumps(sample(tick - start, pond)).encode(),
                                  headers={"Content-Type": "application/json"})
                with urlopen(request, timeout=2) as response:
                    response.read()
            except OSError as error:
                print(f"GPS upload failed: {error}", flush=True)
            time.sleep(max(0, 1 - (time.monotonic() - tick)))
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
