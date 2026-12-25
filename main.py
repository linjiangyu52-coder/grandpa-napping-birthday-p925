#!/usr/bin/env python3
"""Write the birthday-surprise image to /output/entry.png.

The picture: grandpa fast asleep and snoring in his plaid armchair, a cat
asleep on his lap, while his family freezes mid-surprise around him --
grandma with the lit cake, balloons, party hats, confetti in the air, and
everyone caught between shouting and shushing so they do not wake him.
His snore-breath bends the candle flames.
"""
import hashlib
import os
import shutil
import struct
import sys

TITLE = "Shhh — His Snore Is Bending the Candles"

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE = os.path.join(HERE, "entry.png")
DEFAULT_OUTPUT = "/output/entry.png"
MAX_BYTES = 1_048_576
EXPECTED = (1024, 1024)


def jpeg_size(data):
    """Return (width, height) from a JPEG byte string, or None."""
    if data[:2] != b"\xff\xd8":
        return None
    i = 2
    while i + 9 < len(data):
        if data[i] != 0xFF:
            return None
        marker = data[i + 1]
        if marker in (0xC0, 0xC1, 0xC2):
            height, width = struct.unpack(">HH", data[i + 5 : i + 9])
            return width, height
        length = struct.unpack(">H", data[i + 2 : i + 4])[0]
        i += 2 + length
    return None


def png_size(data):
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        return None
    width, height = struct.unpack(">II", data[16:24])
    return width, height


def validate(path):
    with open(path, "rb") as fh:
        data = fh.read()
    if not data:
        raise ValueError("entry image is empty")
    if len(data) > MAX_BYTES:
        raise ValueError(f"entry image is {len(data)} bytes, over {MAX_BYTES}")
    size = png_size(data) or jpeg_size(data)
    if size is None:
        raise ValueError("entry image is neither a whole PNG nor a JPEG")
    if size != EXPECTED:
        raise ValueError(f"entry image is {size}, expected {EXPECTED}")
    return len(data), size


def main():
    output = os.environ.get("ENTRY_OUTPUT", DEFAULT_OUTPUT)
    count, size = validate(SOURCE)
    parent = os.path.dirname(os.path.abspath(output))
    os.makedirs(parent, exist_ok=True)
    shutil.copyfile(SOURCE, output)
    written, written_size = validate(output)
    if written != count or written_size != size:
        raise ValueError("copied image does not match the source image")
    with open(SOURCE, "rb") as fh:
        source_digest = hashlib.sha256(fh.read()).hexdigest()
    with open(output, "rb") as fh:
        output_digest = hashlib.sha256(fh.read()).hexdigest()
    if source_digest != output_digest:
        raise ValueError("copied image digest does not match the source")
    print(TITLE)
    print(f"wrote {output}: {written} bytes, {written_size[0]}x{written_size[1]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
