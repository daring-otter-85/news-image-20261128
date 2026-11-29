#!/usr/bin/env python3
"""Deliver Saturday's front page to the grader.

This repository ships a finished newspaper front page for Saturday
28 November 2026 as ``entry.png``: THE DAILY GLOBE, one lead story
with four more beneath it. The program's only job is to place that
picture, byte for byte, at ``entry.png`` inside the output folder.

The grader sets the output folder through ``$MAKEFUN_OUTPUT_DIR``;
run by hand without the variable, the picture lands beside this
script instead, so a local try never writes anywhere odd. Standard
library only, no network, no clock: every run delivers the same
bytes. The bundled picture is checked before delivery — PNG header,
1024x576 pixels, under the 1 MiB cap — and the delivered copy is
verified against the original by SHA-256.
"""

import hashlib
import os
import shutil
import struct
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
PICTURE = HERE / "entry.png"
NAME = "entry.png"
EXPECTED_SIZE = (1024, 576)
MAX_BYTES = 1_048_576


def destination() -> Path:
    """Where the picture belongs: the grader's folder, else here.

    A blank or whitespace-only variable counts as unset, so a stray
    export cannot send the picture to a relative path by accident.
    """
    folder = (os.environ.get("MAKEFUN_OUTPUT_DIR") or "").strip()
    return Path(folder) if folder else HERE


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def picture_faults(path: Path) -> list[str]:
    """Anything wrong with the bundled picture, in plain words."""
    faults = []
    if path.stat().st_size > MAX_BYTES:
        faults.append(f"{path.name} is over the 1 MiB cap")
    with path.open("rb") as fh:
        head = fh.read(24)
    if len(head) < 24 or head[:8] != b"\x89PNG\r\n\x1a\n" or head[12:16] != b"IHDR":
        faults.append(f"{path.name} has no PNG header")
    elif struct.unpack(">II", head[16:24]) != EXPECTED_SIZE:
        faults.append(f"{path.name} is not {EXPECTED_SIZE[0]}x{EXPECTED_SIZE[1]}")
    return faults


def main() -> int:
    if not PICTURE.is_file():
        print(f"missing picture: {PICTURE}", file=sys.stderr)
        return 1
    faults = picture_faults(PICTURE)
    if faults:
        print("refusing to deliver: " + "; ".join(faults), file=sys.stderr)
        return 1

    out_dir = destination()
    if out_dir.exists() and not out_dir.is_dir():
        print(f"output folder is a file, not a folder: {out_dir}", file=sys.stderr)
        return 1
    out_dir.mkdir(parents=True, exist_ok=True)
    target = out_dir / NAME
    if target.resolve() != PICTURE:
        shutil.copyfile(PICTURE, target)

    if digest(target) != digest(PICTURE):
        print(f"delivery corrupted: {target} differs from {PICTURE}", file=sys.stderr)
        return 1
    print(f"delivered {target} ({target.stat().st_size} bytes, sha256 {digest(target)[:12]})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
