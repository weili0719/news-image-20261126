#!/usr/bin/env python3
"""Publish the 26 November 2026 front page.

Copies entry.jpg from this file's folder to /output/entry.png and checks
the copy byte for byte. Standard library only; no network access.
"""
import hashlib
import os
import sys

PICTURE = "entry.jpg"
DESTINATION = "/output/entry.png"
BLOCK = 128 * 1024


def _beside(name):
    return os.path.join(os.path.dirname(os.path.abspath(__file__)), name)


def _fingerprint(path):
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        while True:
            block = handle.read(BLOCK)
            if not block:
                break
            digest.update(block)
    return digest.hexdigest()


def _transfer(source, target):
    os.makedirs(os.path.dirname(target), exist_ok=True)
    with open(source, "rb") as reader, open(target, "wb") as writer:
        while True:
            chunk = reader.read(BLOCK)
            if not chunk:
                break
            writer.write(chunk)
    if _fingerprint(source) != _fingerprint(target):
        raise SystemExit("copy failed: checksum mismatch")


def run():
    picture = _beside(PICTURE)
    if not os.path.isfile(picture):
        raise SystemExit("missing picture: " + picture)
    _transfer(picture, DESTINATION)
    print("wrote %s (%d bytes)" % (DESTINATION, os.path.getsize(DESTINATION)))


if __name__ == "__main__":
    run()
