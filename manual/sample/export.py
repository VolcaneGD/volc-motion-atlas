"""VMA 0.1.1 example. Use only a trusted executable and FFmpeg DLL directory."""
import argparse
import json
from pathlib import Path
import struct
import subprocess
import sys


def invoke(exe, operation, expected, *args):
    p = subprocess.run([str(exe), operation, *map(str, args)],
                       stdin=subprocess.DEVNULL, capture_output=True, timeout=150)
    try:
        result = json.loads(p.stdout)
    except (ValueError, UnicodeError) as exc:
        raise ValueError(f"{operation}: invalid stdout (exit {p.returncode})") from exc
    if not isinstance(result, dict):
        raise ValueError(f"{operation}: expected a JSON object")
    if p.returncode != 0 or result.get("status") != expected:
        # Do not echo local paths or raw diagnostics into agent logs.
        raise ValueError(f"{operation}: {result.get('status')} (exit {p.returncode})")
    return result


def run(args):
    exe, dll, video, out = (p.resolve() for p in
                            (args.exe, args.dll, args.video, args.out))
    if not exe.is_file() or not dll.is_dir() or not video.is_file():
        raise ValueError("Check executable, DLL directory and video")
    if not out.parent.is_dir() or out.exists() or args.out.is_symlink():
        raise ValueError("Select a new destination under an existing directory")
    rows, cols = args.grid
    if rows < 1 or cols < 1 or rows * cols > 65536:
        raise ValueError("Invalid grid")
    invoke(exe, "probe", "compatible", dll)
    invoke(exe, "inspect", "video_stream_found", dll, video)
    result = invoke(exe, "export", "exported", dll, video, out, "png",
                    "--decode", "cpu", "--grid", f"{rows}x{cols}")
    with (out / "sheet.png").open("rb") as stream:
        header = stream.read(24)
    if len(header) != 24 or header[:8] != b"\x89PNG\r\n\x1a\n" or header[12:16] != b"IHDR":
        raise ValueError("Missing PNG header")
    w, h = struct.unpack(">II", header[16:24])
    frames = json.loads((out / "frames.json").read_bytes())["frames"]
    if not isinstance(frames, list) or len(frames) != rows * cols or result["frames"] != len(frames):
        raise ValueError("Unexpected frame count")
    for i, f in enumerate(frames):
        if (f["file"] != "sheet.png" or f["index"] != i or f["duration_us"] <= 0
                or f["width"] <= 0 or f["height"] <= 0
                or not 0 <= f["x"] <= w - f["width"]
                or not 0 <= f["y"] <= h - f["height"]):
            raise ValueError(f"Invalid frame {i}")
    return dict(status="verified", frames=len(frames), width=w, height=h,
                duration_us=sum(f["duration_us"] for f in frames),
                processing_backend=result["processing_backend"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("exe", "dll", "video", "out"):
        parser.add_argument(name, type=Path)
    parser.add_argument("--grid", type=int, nargs=2, metavar=("ROWS", "COLS"), default=(3, 4))
    args = parser.parse_args()
    try:
        print(json.dumps(run(args)))
    except (OSError, ValueError, KeyError, TypeError, subprocess.TimeoutExpired) as exc:
        detail = str(exc) if type(exc) is ValueError else type(exc).__name__
        print(json.dumps(dict(status="failed", reason=detail)), file=sys.stderr)
        sys.exit(1)
