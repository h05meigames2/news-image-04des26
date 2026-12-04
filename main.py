#!/usr/bin/env python3
"""Place the finished front page where the grader collects it.

The picture is drawn before submission by gen_image.py and kept in this
repository as entry.png. This entrypoint only moves those exact bytes into
the output directory, so every run writes identical output without any
network access or third-party package.
"""
from os import environ
from pathlib import Path

SOURCE = Path(__file__).resolve().parent / "entry.png"
TARGET = Path(environ.get("MAKEFUN_OUTPUT_DIR", "/output")) / "entry.png"


def place_front_page():
    TARGET.parent.mkdir(parents=True, exist_ok=True)
    TARGET.write_bytes(SOURCE.read_bytes())


if __name__ == "__main__":
    place_front_page()
