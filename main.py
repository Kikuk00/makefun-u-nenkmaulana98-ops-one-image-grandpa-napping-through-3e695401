#!/usr/bin/env python3
"""Copy the bundled 1024x1024 entry image to /output/entry.png.

The image is a wordless warm cartoon: grandpa fast asleep in his
favorite armchair, party hat slipped over one eye and a red balloon
tied to his wrist, while his family freezes mid-surprise around him
with a candle-lit cake, balloons and confetti, and the dog sits at
his feet in a matching party hat.
"""
import hashlib
import shutil
import struct
from pathlib import Path

MAX_BYTES = 1_048_576  # 1 MiB gate limit
EXPECTED = (1024, 1024)


def png_dimensions(data: bytes) -> tuple[int, int]:
    """Read width/height from a PNG IHDR chunk using only the stdlib."""
    if data[:8] != b"\x89PNG\r\n\x1a\n" or data[12:16] != b"IHDR":
        raise ValueError("entry.png is not a PNG file")
    return struct.unpack(">II", data[16:24])


def main() -> None:
    src = Path(__file__).resolve().parent / "entry.png"
    if not src.is_file():
        raise FileNotFoundError(f"bundled image missing: {src}")
    data = src.read_bytes()
    assert 0 < len(data) <= MAX_BYTES, f"entry.png is {len(data)} bytes"
    dims = png_dimensions(data)
    assert dims == EXPECTED, f"entry.png is {dims[0]}x{dims[1]}, want 1024x1024"
    dst = Path("/output/entry.png")
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(src, dst)
    # Verify the copy is byte-identical, not merely the same size.
    assert hashlib.sha256(dst.read_bytes()).digest() == hashlib.sha256(data).digest()
    print(f"wrote {dst} ({len(data)} bytes, {dims[0]}x{dims[1]})")


if __name__ == "__main__":
    main()
