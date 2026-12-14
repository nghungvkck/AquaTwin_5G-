import argparse
import json
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path


class Receiver(BaseHTTPRequestHandler):
    def do_POST(self):
        if self.path != "/api/measurements":
            self.send_error(404)
            return
        try:
            size = int(self.headers.get("Content-Length", "0"))
            if not 0 < size <= 4096:
                raise ValueError("Invalid payload size")
            sample = json.loads(self.rfile.read(size))
            if not isinstance(sample, dict) or not sample.get("device_id"):
                raise ValueError("Missing device_id")
        except ValueError:
            self.send_error(400, "Invalid measurement")
            return

        with self.server.output.open("a", encoding="utf-8") as output:
            output.write(json.dumps(sample) + "\n")
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(b'{"received": true}\n')


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8000)
    parser.add_argument("--output", type=Path, default=Path("measurements.jsonl"))
    args = parser.parse_args()
    with HTTPServer((args.host, args.port), Receiver) as server:
        server.output = args.output
        print(f"Listening on {args.host}:{args.port}", flush=True)
        server.serve_forever()


if __name__ == "__main__":
    main()
