import argparse
import shutil
import subprocess
from queue import Empty, Full, Queue
from threading import Event, Thread
from urllib.request import Request, urlopen


def frames_from(stream):
    pending = bytearray()
    while chunk := stream.read1(65536):
        pending.extend(chunk)
        while True:
            start = pending.find(b"\xff\xd8")
            if start < 0:
                del pending[:-1]
                break
            end = pending.find(b"\xff\xd9", start + 2)
            if end < 0:
                del pending[:start]
                break
            yield bytes(pending[start:end + 2])
            del pending[:end + 2]


def upload_frames(endpoint, frames, stopped):
    while not stopped.is_set():
        try:
            frame = frames.get(timeout=0.2)
        except Empty:
            continue
        try:
            request = Request(endpoint, data=frame, headers={"Content-Type": "image/jpeg"})
            with urlopen(request, timeout=2) as response:
                response.read()
        except OSError as error:
            print(f"Camera upload failed: {error}", flush=True)
            stopped.wait(0.5)


def main():
    parser = argparse.ArgumentParser(description="Stream Raspberry Pi camera frames")
    parser.add_argument("receiver", help="Receiver base URL")
    parser.add_argument("--fps", type=int, default=10)
    args = parser.parse_args()
    if args.fps <= 0:
        parser.error("--fps must be positive")
    camera = shutil.which("rpicam-vid") or shutil.which("libcamera-vid")
    if camera is None:
        parser.error("rpicam-vid or libcamera-vid is required")

    frames = Queue(maxsize=1)
    stopped = Event()
    endpoint = args.receiver.rstrip("/") + "/api/camera"
    uploader = Thread(target=upload_frames, args=(endpoint, frames, stopped))
    with subprocess.Popen(
        [camera, "--nopreview", "--timeout", "0", "--codec", "mjpeg",
         "--width", "640", "--height", "480", "--framerate", str(args.fps),
         "--output", "-"],
        stdout=subprocess.PIPE,
    ) as capture:
        uploader.start()
        try:
            for frame in frames_from(capture.stdout):
                try:
                    frames.put_nowait(frame)
                except Full:
                    try:
                        frames.get_nowait()
                    except Empty:
                        pass
                    frames.put_nowait(frame)
            if capture.wait():
                parser.exit(1, "Camera capture stopped with an error.\n")
        except KeyboardInterrupt:
            pass
        finally:
            stopped.set()
            if capture.poll() is None:
                capture.terminate()
            uploader.join()


if __name__ == "__main__":
    main()
