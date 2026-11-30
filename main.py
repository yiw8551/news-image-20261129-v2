#!/usr/bin/env python3
"""Entry point: copy the pre-rendered entry.png to the output directory.

Pure Python standard library. The image is drawn at build time by
render.py; this program only copies it, so both runs write the same
bytes. Output goes to argv[1], $MAKEFUN_OUTPUT_DIR, or output/.
"""

import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def main():
    if len(sys.argv) > 1:
        outdir = sys.argv[1]
    elif os.environ.get("MAKEFUN_OUTPUT_DIR"):
        outdir = os.environ["MAKEFUN_OUTPUT_DIR"]
    else:
        outdir = "output"
    os.makedirs(outdir, exist_ok=True)
    shutil.copyfile(os.path.join(HERE, "entry.png"),
                    os.path.join(outdir, "entry.png"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
