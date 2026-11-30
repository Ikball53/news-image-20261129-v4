#!/usr/bin/env python3
"""Publish the v4 front page for news-image-20261129.

The artwork (entry.png) is rendered locally ahead of time. This script
only moves bytes: it copies the entry.png sitting next to this file into
the output folder the grader reads. It uses nothing but the Python
standard library, because the grading sandbox cannot run Pillow.
"""

import hashlib
import os
import pathlib
import shutil
import sys


def _digest(path):
    """Return the SHA-256 hex digest of the file at *path*."""
    hasher = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            hasher.update(chunk)
    return hasher.hexdigest()


def publish():
    """Copy entry.png to /output/entry.png and verify the copy."""
    here = pathlib.Path(__file__).resolve().parent
    source = here / "entry.png"
    out_dir = pathlib.Path(os.environ.get("OUTPUT_DIR", "/output"))
    out_dir.mkdir(parents=True, exist_ok=True)
    target = out_dir / "entry.png"
    if not source.is_file():
        print("entry.png missing next to main.py", file=sys.stderr)
        return 1
    shutil.copyfile(source, target)
    before = _digest(source)
    after = _digest(target)
    if before != after:
        print("copy mismatch: source and target differ", file=sys.stderr)
        return 1
    print(f"published {target} ({target.stat().st_size} bytes, sha256 {after})")
    return 0


if __name__ == "__main__":
    raise SystemExit(publish())
