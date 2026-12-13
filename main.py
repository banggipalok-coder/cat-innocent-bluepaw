#!/usr/bin/env python3
"""1 Blue Paw, 9 Prints, 0 Confessions — grader copy program.

The entry image is a procedural single-frame gag (a large orange cat
sitting innocently beside its own blue paw-print trail leading back to
a tipped paint can). It was drawn with Pillow drawing code during the
build session, and the resulting PNG is committed in this repository
as entry.png.

The make.fun grader image provides only the Python standard library,
so this program uses no third-party imports. It validates the
committed entry.png next to this script (PNG signature, size limit,
IHDR dimensions) and copies it byte-for-byte into the grader output
directory as entry.png, then verifies the copy by SHA-256. It never
writes into the script directory and never reads paths relative to
the current working directory.
"""
import hashlib
import os
import struct
import sys
from pathlib import Path

PNG_MAGIC = b"\x89PNG\r\n\x1a\n"
MAX_BYTES = 1024 * 1024  # 1 MiB
MAX_DIM = 1024


def fail(message):
    print(f"error: {message}", file=sys.stderr)
    sys.exit(1)


def main():
    src = Path(__file__).resolve().with_name("entry.png")
    if not src.is_file():
        fail(f"source image not found: {src}")
    data = src.read_bytes()
    if len(data) > MAX_BYTES:
        fail(f"source image too large: {len(data)} bytes > {MAX_BYTES}")
    if len(data) < 24 or not data.startswith(PNG_MAGIC):
        fail("source image is not a PNG (bad signature)")
    if data[12:16] != b"IHDR":
        fail("source image is not a PNG (missing IHDR chunk)")
    width, height = struct.unpack(">II", data[16:24])
    if width <= 0 or height <= 0 or width > MAX_DIM or height > MAX_DIM:
        fail(f"invalid dimensions: {width}x{height} (must be 1..{MAX_DIM})")

    src_hash = hashlib.sha256(data).hexdigest()

    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, "entry.png")
    with open(out_path, "wb") as fh:
        fh.write(data)

    with open(out_path, "rb") as fh:
        written = fh.read()
    out_hash = hashlib.sha256(written).hexdigest()
    if out_hash != src_hash:
        fail(f"copy verification failed: {out_hash} != {src_hash}")

    print(f"wrote {out_path} {width}x{height} sha256={out_hash}")
    sys.exit(0)


if __name__ == "__main__":
    main()
