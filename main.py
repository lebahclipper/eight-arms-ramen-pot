#!/usr/bin/env python3
"""Eight Arms, One Ramen Pot — make.fun entry.

A focused octopus chef in a hachimaki headband runs a busy ramen kitchen
with all eight arms: stirring the pot, lifting noodles, ladling broth and
serving steaming bowls across a crowded, lantern-lit counter.

The artwork ships as ``entry.png`` next to this script; running the script
copies it to ``/output/entry.png``. Set ``OUTPUT_DIR`` to override the
output directory (used for local tests).
"""

import os
import shutil
import struct
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ARTWORK = HERE / "entry.png"
DEFAULT_OUTPUT_DIR = Path("/output")
OUTPUT_NAME = "entry.png"

MAX_BYTES = 1024 * 1024  # 1 MiB bounty limit
MAX_SIDE = 1024  # bounty limit per side
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"


def resolve_output_dir() -> Path:
    """Return the output directory, honouring the OUTPUT_DIR override."""
    override = os.environ.get("OUTPUT_DIR", "").strip()
    return Path(override) if override else DEFAULT_OUTPUT_DIR


def png_dimensions(path: Path) -> tuple[int, int]:
    """Read (width, height) from a PNG IHDR chunk without dependencies."""
    with path.open("rb") as handle:
        header = handle.read(24)
    if len(header) < 24 or not header.startswith(PNG_SIGNATURE):
        raise ValueError(f"{path} is not a valid PNG file")
    width, height = struct.unpack(">II", header[16:24])
    return width, height


def validate_artwork(path: Path) -> tuple[int, int, int]:
    """Check the artwork exists and fits the bounty limits."""
    if not path.is_file():
        raise FileNotFoundError(f"Bundled artwork missing: {path}")
    size = path.stat().st_size
    width, height = png_dimensions(path)
    if size > MAX_BYTES:
        raise ValueError(f"Artwork is {size} bytes, over the 1 MiB limit")
    if width > MAX_SIDE or height > MAX_SIDE:
        raise ValueError(f"Artwork is {width}x{height}, over 1024x1024")
    return width, height, size


def copy_artwork(source: Path, output_dir: Path) -> Path:
    """Copy the artwork into the output directory and return its path."""
    output_dir.mkdir(parents=True, exist_ok=True)
    destination = output_dir / OUTPUT_NAME
    shutil.copyfile(source, destination)
    return destination


def main() -> int:
    try:
        width, height, size = validate_artwork(ARTWORK)
        destination = copy_artwork(ARTWORK, resolve_output_dir())
    except (OSError, ValueError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 1
    print(f"Wrote {destination} ({width}x{height} PNG, {size} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
