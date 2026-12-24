#!/usr/bin/env python3
"""Write 'The Wobbly Teapot', No. 7 shopfront picture as a 600x800 PNG.

The picture itself was rendered once, ahead of time, and ships beside this
file as shopfront.png.  This program uses only the Python standard library:
it finds that image relative to its own location (never the caller's working
directory), checks that it really is a PNG of the promised size, and copies
its bytes to the output path.  That keeps the run working in a bare
interpreter with no third-party packages installed.
"""
import os
import struct
import sys

ASSET_NAME = "shopfront.png"
DEFAULT_OUTPUT = "/output/entry.png"
EXPECTED_WIDTH = 600
EXPECTED_HEIGHT = 800
MAX_BYTES = 1024 * 1024          # stay under 1 MiB
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"


def asset_path():
    """Path of the shipped picture, anchored to this file's directory."""
    here = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(here, ASSET_NAME)


def check_png(data):
    """Raise ValueError unless data is a PNG of the expected dimensions."""
    if len(data) > MAX_BYTES:
        raise ValueError(
            "picture is %d bytes, over the %d byte cap"
            % (len(data), MAX_BYTES))
    if len(data) < 24 or not data.startswith(PNG_SIGNATURE):
        raise ValueError("shipped picture is not a PNG file")
    # The first chunk must be IHDR; its payload starts with width, height.
    chunk_len, chunk_type = struct.unpack(">I4s", data[8:16])
    if chunk_type != b"IHDR" or chunk_len < 13:
        raise ValueError("PNG is missing its IHDR header chunk")
    width, height = struct.unpack(">II", data[16:24])
    if (width, height) != (EXPECTED_WIDTH, EXPECTED_HEIGHT):
        raise ValueError(
            "picture is %dx%d, expected %dx%d"
            % (width, height, EXPECTED_WIDTH, EXPECTED_HEIGHT))
    # A complete PNG ends with the empty IEND chunk (length, type, CRC).
    # Checking the trailer catches a truncated asset before we emit it.
    if len(data) < 12 or data[-8:-4] != b"IEND":
        raise ValueError("PNG is truncated: no IEND trailer chunk")
    return width, height


def emit(output_path):
    with open(asset_path(), "rb") as fh:
        data = fh.read()
    width, height = check_png(data)

    parent = os.path.dirname(os.path.abspath(output_path))
    if parent:
        os.makedirs(parent, exist_ok=True)
    with open(output_path, "wb") as fh:
        fh.write(data)
    try:
        os.chmod(output_path, 0o644)
    except OSError:
        pass                     # readability is best-effort, not fatal
    print("wrote %s %dx%d %d bytes" % (output_path, width, height, len(data)))
    return 0


def main(argv):
    if len(argv) > 2:
        sys.stderr.write("usage: main.py [output-path]\n")
        return 2
    output_path = argv[1] if len(argv) == 2 else DEFAULT_OUTPUT
    try:
        return emit(output_path)
    except (OSError, ValueError) as exc:
        sys.stderr.write("error: %s\n" % exc)
        return 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
