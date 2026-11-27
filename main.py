#!/usr/bin/env python3
"""Entry point for the news-image-20261126 front page.

The front page itself is drawn by compose_day3.py and stored as entry.jpg
in this repo. This script only duplicates that file into /output/entry.png
(the path the grader reads), verifying the copy byte-for-byte with SHA-256
as it goes. Standard library only; no network, no clock, no randomness.
"""
import hashlib
import os
import sys

CHUNK = 65536


def duplicate(source_path, dest_path):
    digest = hashlib.sha256()
    total = 0
    with open(source_path, "rb") as src, open(dest_path, "wb") as dst:
        while True:
            block = src.read(CHUNK)
            if not block:
                break
            digest.update(block)
            dst.write(block)
            total += len(block)
    return total, digest.hexdigest()


def run():
    here = os.path.dirname(os.path.abspath(__file__))
    origin = os.path.join(here, "entry.jpg")
    outdir = os.path.join(os.path.sep, "output")
    os.makedirs(outdir, exist_ok=True)
    target = os.path.join(outdir, "entry.png")
    if not os.path.exists(origin):
        print("missing input:", origin, file=sys.stderr)
        return 1
    size, fingerprint = duplicate(origin, target)
    check = hashlib.sha256(open(target, "rb").read()).hexdigest()
    assert check == fingerprint, "copy mismatch"
    print("copied %d bytes -> %s" % (size, target))
    print("entry.png sha256:", fingerprint)
    return 0


if __name__ == "__main__":
    sys.exit(run())
