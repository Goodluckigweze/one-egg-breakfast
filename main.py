#!/usr/bin/env python3
"""One Egg, One Legendary Breakfast — entry program.

The dish is "The Last Egg": a single egg poached in a small cast-iron
pan of smoky tomato-and-bean shakshuka, served with sourdough soldiers
for dipping. One egg, stretched by plain pantry staples (canned
tomatoes, white beans, bread, paprika, parsley) into a generous pan
breakfast, photographed in warm morning light with steam rising and a
small kraft card naming the dish.

This program writes the finished plate photograph to /output/entry.png.
It is deterministic: the same bytes go out on every run, because the
image is shipped in this repository as breakfast.png and copied
byte-for-byte. No network, no randomness, standard library only.
"""

import hashlib
import os
import shutil
import struct
import sys
from pathlib import Path

SOURCE = Path(__file__).resolve().parent / "breakfast.png"
OUTPUT = Path(os.environ.get("ENTRY_OUTPUT", "/output/entry.png"))

PNG_MAGIC = b"\x89PNG\r\n\x1a\n"
MAX_BYTES = 1_048_576  # gate: at most 1 MiB
MAX_SIDE = 1024  # gate: at most 1024 by 1024 pixels


def png_dimensions(data: bytes) -> tuple[int, int]:
    """Width and height from the PNG IHDR chunk (bytes 16..24)."""
    return struct.unpack(">II", data[16:24])


def main() -> int:
    if not SOURCE.is_file():
        print(f"missing source image: {SOURCE}", file=sys.stderr)
        return 1
    source = SOURCE.read_bytes()
    if not source.startswith(PNG_MAGIC):
        print("source image is not a PNG", file=sys.stderr)
        return 1
    width, height = png_dimensions(source)
    if len(source) > MAX_BYTES:
        print(f"source image {len(source)} bytes exceeds the 1 MiB gate",
              file=sys.stderr)
        return 1
    if width > MAX_SIDE or height > MAX_SIDE:
        print(f"source image {width}x{height} exceeds the 1024x1024 gate",
              file=sys.stderr)
        return 1
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(SOURCE, OUTPUT)
    data = OUTPUT.read_bytes()
    if hashlib.sha256(data).hexdigest() != hashlib.sha256(source).hexdigest():
        print("output does not match the source image", file=sys.stderr)
        return 1
    print(f"wrote {OUTPUT} ({len(data)} bytes, {width}x{height})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
