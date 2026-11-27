#!/usr/bin/env python3
"""Round 5 entry point: World News in One Image, Thursday 26 November 2026.

The front page is drawn by compose_day4.py and rendered on the build
machine; the finished picture is stored in this repo as entry.jpg. This
script does not draw anything: it only places that picture at
/output/entry.png, the path the grader reads, and proves the placed copy
is intact by comparing its SHA-256 with the digest recorded at render
time. Standard library only: no images, no fonts, no network, no clock,
no randomness, no subprocess.
"""
import hashlib
import os
import shutil
import sys

RECORDED_DIGEST = "7e61984ce96b20ea7a4ab36f649264572a0379cd0565832b3f9cfb52e98b535e"
RECORDED_SIZE = 474408
JPEG_MAGIC = b"\xff\xd8\xff"
SOURCE_NAME = "entry.jpg"
DEST_DIR = "/output"
DEST_NAME = "entry.png"
READ_BLOCK = 1 << 16


def _sha256_file(path):
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        while True:
            piece = handle.read(READ_BLOCK)
            if not piece:
                break
            digest.update(piece)
    return digest.hexdigest()


def _refuse(message):
    print("round5 stub: refusing to continue:", message, file=sys.stderr)
    return 1


def _inspect_source(path):
    """Return (size, magic_ok) for the candidate entry.jpg."""
    with open(path, "rb") as handle:
        head = handle.read(3)
    size = os.path.getsize(path)
    return size, head == JPEG_MAGIC


def main():
    folder = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(folder, SOURCE_NAME)
    if not os.path.isfile(source):
        return _refuse("entry.jpg is not present beside main.py "
                       "(expected %s)" % source)
    size, magic_ok = _inspect_source(source)
    if not magic_ok:
        return _refuse("entry.jpg is not a JPEG: first bytes are not "
                       "FF D8 FF, so refusing to place it")
    if size != RECORDED_SIZE:
        return _refuse("entry.jpg size mismatch: got %d bytes, expected "
                       "%d bytes" % (size, RECORDED_SIZE))
    found = _sha256_file(source)
    if found != RECORDED_DIGEST:
        return _refuse(
            "entry.jpg digest mismatch: got %s, expected %s"
            % (found, RECORDED_DIGEST)
        )
    os.makedirs(DEST_DIR, exist_ok=True)
    target = os.path.join(DEST_DIR, DEST_NAME)
    shutil.copyfile(source, target)
    placed = _sha256_file(target)
    if placed != RECORDED_DIGEST:
        return _refuse(
            "placed copy at %s failed verification: got %s, expected %s"
            % (target, placed, RECORDED_DIGEST)
        )
    size = os.path.getsize(target)
    print("placed %d bytes at %s" % (size, target))
    print("sha256: %s" % placed)
    return 0


if __name__ == "__main__":
    sys.exit(main())
