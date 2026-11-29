"""Deliver the finished front-page image for the news-image-20261128 entry.

The artwork itself (entry.png, a 1024x576 newspaper front page) ships inside
this repository.  This program's only job is to hand that file to the grader:
it copies entry.png into the directory named by the MAKEFUN_OUTPUT_DIR
environment variable, or leaves the copy next to this script when the
variable is not set.

Everything here uses the Python standard library on purpose.  The grading
machine runs this file offline in a bare interpreter, so the script must not
depend on any third-party package being installed.

Before reporting success the script double-checks its own work:

* the bundled source really is a PNG with the expected 1024x576 canvas;
* the delivered copy is byte-for-byte identical to the source (SHA-256).

Any problem aborts the run with a non-zero exit code and a message on stderr.
"""

import hashlib
import os
import shutil
import struct
import sys
from pathlib import Path

# Geometry the finished front page is supposed to have.
WANTED_WIDTH = 1024
WANTED_HEIGHT = 576

# Every PNG file starts with these eight bytes; the width and height then
# live in the IHDR chunk as two big-endian unsigned integers.
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
_HEADER_READ = 24  # signature (8) + chunk length (4) + "IHDR" (4) + w/h (8)

CHUNK = 64 * 1024  # read files for hashing in 64 KiB slices


class DeliveryError(RuntimeError):
    """Raised when the image cannot be delivered or fails a check."""


def canvas_size(png_path):
    """Return (width, height) read from a PNG header, or raise."""
    with open(png_path, "rb") as handle:
        header = handle.read(_HEADER_READ)
    if len(header) < _HEADER_READ or not header.startswith(PNG_SIGNATURE):
        raise DeliveryError(f"{png_path} is not a PNG file")
    if header[12:16] != b"IHDR":
        raise DeliveryError(f"{png_path} has no IHDR chunk where expected")
    width, height = struct.unpack(">II", header[16:24])
    return width, height


def fingerprint(path):
    """SHA-256 hex digest of a file, streamed so big files stay cheap."""
    hasher = hashlib.sha256()
    with open(path, "rb") as handle:
        while True:
            block = handle.read(CHUNK)
            if not block:
                break
            hasher.update(block)
    return hasher.hexdigest()


def require_front_page(path, role):
    """Check that *path* is the 1024x576 front page this entry promises."""
    size = canvas_size(path)
    if size != (WANTED_WIDTH, WANTED_HEIGHT):
        raise DeliveryError(
            f"{role} image is {size[0]}x{size[1]}, "
            f"expected {WANTED_WIDTH}x{WANTED_HEIGHT}: {path}"
        )


def pick_destination(script_home):
    """Where the grader wants the image: $MAKEFUN_OUTPUT_DIR or local."""
    configured = os.environ.get("MAKEFUN_OUTPUT_DIR", "").strip()
    folder = Path(configured) if configured else script_home
    return folder / "entry.png"


def run():
    script_home = Path(__file__).resolve().parent
    source = script_home / "entry.png"
    if not source.is_file():
        raise DeliveryError(f"bundled artwork is missing: {source}")
    require_front_page(source, "source")

    target = pick_destination(script_home)
    if target.resolve() == source.resolve():
        # No copy needed: the file is already where it belongs.
        print(f"entry.png already in place at {target}")
    else:
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, target)

    require_front_page(target, "delivered")
    if target.stat().st_size != source.stat().st_size:
        raise DeliveryError(
            "delivered copy has the wrong length: "
            f"{target.stat().st_size} bytes delivered, "
            f"{source.stat().st_size} bytes expected"
        )
    if fingerprint(target) != fingerprint(source):
        raise DeliveryError("delivered copy differs from the bundled source")
    print(f"delivered {target} ({target.stat().st_size} bytes, verified)")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(run())
    except DeliveryError as problem:
        print(f"delivery failed: {problem}", file=sys.stderr)
        sys.exit(1)
    except OSError as problem:
        print(f"delivery failed: {problem}", file=sys.stderr)
        sys.exit(1)
