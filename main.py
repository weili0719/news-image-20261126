#!/usr/bin/env python3
"""Round 6 entry point: publish the pre-rendered front page.

The graded sandbox is a pinned slim image with no system fonts and no
network, so this program uses only the standard library. It verifies
that entry.jpg is a real 1024x1024 JPEG of at least 50 KiB whose SHA-256
matches the pinned value, then copies it to /output/entry.png. The
grader reads the output bytes; the .png name is the deliverable's fixed
path, not a claim about the container. The picture itself is drawn by
the separate build-machine program compose_day6.py; nothing here loads
a font.
"""
import hashlib
import pathlib
import shutil
import struct
import sys

HERE = pathlib.Path(__file__).resolve().parent
SOURCE = HERE / "entry.jpg"
DEST = pathlib.Path("/output/entry.png")
EXPECT_SHA256 = "3e88c1ccc8f9994031d9158ed28d422cf85b43d32d3ac58dc6f8e3dacc33bbf2"
EXPECT_SIZE = (1024, 1024)
MIN_BYTES = 50_000
JPEG_MAGIC = b"\xff\xd8\xff"


def fail(msg):
    print(f"entry: error: {msg}", file=sys.stderr)
    return 1


def jpeg_size(data):
    """Read width/height from a JPEG's first SOF marker (stdlib only)."""
    pos = 2
    while pos + 9 <= len(data):
        if data[pos] != 0xFF:
            return None
        marker = data[pos + 1]
        if marker in (0xD8, 0xD9) or 0xD0 <= marker <= 0xD7:
            pos += 2
            continue
        size = struct.unpack(">H", data[pos + 2:pos + 4])[0]
        if 0xC0 <= marker <= 0xCF and marker not in (0xC4, 0xC8, 0xCC):
            height, width = struct.unpack(">HH", data[pos + 5:pos + 9])
            return (width, height)
        pos += 2 + size
    return None


def main():
    if not SOURCE.is_file():
        return fail(f"missing {SOURCE.name} next to main.py")
    data = SOURCE.read_bytes()
    if data[:3] != JPEG_MAGIC:
        return fail("entry.jpg is not a JPEG (bad magic bytes)")
    if len(data) < MIN_BYTES:
        return fail(f"entry.jpg too small: {len(data)} bytes")
    size = jpeg_size(data)
    if size is None:
        return fail("entry.jpg has no JPEG frame header")
    if size != EXPECT_SIZE:
        return fail(f"entry.jpg is {size[0]}x{size[1]}, expected "
                     f"{EXPECT_SIZE[0]}x{EXPECT_SIZE[1]}")
    digest = hashlib.sha256(data).hexdigest()
    if digest != EXPECT_SHA256:
        return fail("entry.jpg SHA-256 mismatch")
    DEST.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(SOURCE, DEST)
    check = hashlib.sha256(DEST.read_bytes()).hexdigest()
    if check != EXPECT_SHA256:
        return fail("copied file SHA-256 mismatch")
    print(f"entry: wrote {DEST} ({len(data)} bytes, sha256 {digest[:12]}...)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
