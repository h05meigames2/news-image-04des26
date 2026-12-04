#!/usr/bin/env python3
"""Entry program for news-image-20261204 (make.fun).

Copies the pre-drawn front page entry.png (built by gen_image.py in this
repository) to the grader's output directory. Standard library only, no
network, deterministic: the same bytes are written on every run.
"""
import os
import shutil

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
os.makedirs(OUT, exist_ok=True)
shutil.copyfile(os.path.join(HERE, "entry.png"),
                os.path.join(OUT, "entry.png"))
