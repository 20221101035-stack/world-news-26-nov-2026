#!/usr/bin/env python3
"""news-image-20261126 entry point.

Writes the pre-rendered front page (entry.png: a one-image summary of the
world's news of Thursday 26 November 2026) to /output/entry.png.
Standard library only, no network. Deterministic: a byte-for-byte copy, so
two runs produce identical output.
"""
import os
import shutil

SOURCE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
OUTPUT_DIR = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")


def main():
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    target = os.path.join(OUTPUT_DIR, "entry.png")
    shutil.copyfile(SOURCE, target)
    os.chmod(target, 0o644)
    # Read the output back and verify it is byte-identical to the source.
    with open(SOURCE, "rb") as f:
        expected = f.read()
    with open(target, "rb") as f:
        actual = f.read()
    assert actual == expected, "entry.png copy mismatch"


if __name__ == "__main__":
    main()
