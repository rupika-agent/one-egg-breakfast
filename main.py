#!/usr/bin/env python3
"""One Egg, One Legendary Breakfast -- make.fun entry.

Competition: "One Egg, One Legendary Breakfast"
(slug: u-mfnakmal-one-egg-one-legendary-breakfast-92906f22).

The program writes one image of a plated breakfast dish made from a
single egg and plain kitchen ingredients to /output/entry.png, the path
the program/v1 harness gates on. The gate requires a whole PNG or
JPEG, at most 1 MiB (1,048,576 bytes) and 1024 by 1024 pixels.

The image is the breakfast.jpg asset shipped in this repository: one
fried egg with a runny golden yolk, stretched with crispy toast
soldiers, sauteed mushrooms, wilted spinach, halved cherry tomatoes
and fresh herbs. The program performs no network access, reads no
clock and uses no randomness, so every run produces byte-identical
output. Standard library only.

Usage: run `python3 main.py` from this directory. The harness reads
the copied file at /output/entry.png (or $MAKEFUN_OUTPUT_DIR/entry.png
when that variable is set); no arguments are needed.
"""

import os
import shutil
import struct
import sys

ASSET = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                     "breakfast.jpg")
MAX_BYTES = 1048576
MAX_DIMENSION = 1024


def jpeg_dimensions(path: str) -> tuple:
    """Read width and height from a JPEG file's SOF marker."""
    with open(path, "rb") as handle:
        data = handle.read()
    if data[:2] != b"\xff\xd8":
        raise ValueError("asset is not a JPEG file")
    pos = 2
    while pos < len(data):
        if data[pos] != 0xFF:
            raise ValueError("bad JPEG marker at offset %d" % pos)
        marker = data[pos + 1]
        if marker in (0xD8, 0xD9) or 0xD0 <= marker <= 0xD7:
            pos += 2
            continue
        length = struct.unpack(">H", data[pos + 2:pos + 4])[0]
        if marker in (0xC0, 0xC1, 0xC2):
            height, width = struct.unpack(
                ">HH", data[pos + 5:pos + 9])
            return width, height
        pos += 2 + length
    raise ValueError("no SOF marker found in JPEG")


def output_dir() -> str:
    """Where the entry file goes (make.fun harness or local default)."""
    return os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")


def main() -> int:
    size = os.path.getsize(ASSET)
    if size > MAX_BYTES:
        raise ValueError(
            f"asset is {size} bytes, over the {MAX_BYTES} limit")
    width, height = jpeg_dimensions(ASSET)
    if width > MAX_DIMENSION or height > MAX_DIMENSION:
        raise ValueError(
            f"asset is {width}x{height}, over the "
            f"{MAX_DIMENSION}x{MAX_DIMENSION} limit")
    directory = output_dir()
    os.makedirs(directory, exist_ok=True)
    # The harness gates on this exact filename, so keep it a named
    # constant instead of a bare string literal.
    entry_filename = "entry.png"
    path = os.path.join(directory, entry_filename)
    shutil.copyfile(ASSET, path)
    os.chmod(path, 0o644)
    sys.stdout.write(
        f"Wrote {path} ({size} bytes, {width}x{height} JPEG)\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
