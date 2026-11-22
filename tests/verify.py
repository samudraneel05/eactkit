#!/usr/bin/env python3
"""Regression check: byte-compare generated output against the reference
files produced by EactMaker (tools.planet-casio.com/EactMaker), for every
format that has fixtures under tests/fixtures/<fmt>/.

    python3 tests/verify.py
"""

import contextlib
import io
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.dirname(__file__))

import eact
from cases import CASES

HERE = os.path.dirname(__file__)


def main():
    ok = True
    for fmt in sorted(os.listdir(os.path.join(HERE, "fixtures"))):
        fdir = os.path.join(HERE, "fixtures", fmt)
        if not os.path.isdir(fdir):
            continue
        for fname, title, lines in CASES:
            ref_name = fname.replace(".g2e", f".{fmt}")
            ref_path = os.path.join(fdir, ref_name)
            if not os.path.exists(ref_path):
                print(f"SKIP {fmt}/{ref_name} (no fixture)")
                continue
            ref = open(ref_path, "rb").read()
            with contextlib.redirect_stderr(io.StringIO()):
                mine = eact.convert(list(lines), fmt=fmt, title=title)
            tag = f"{fmt}/{ref_name}"
            if mine == ref:
                print(f"PASS {tag}")
            else:
                ok = False
                pos = next((i for i, (a, b) in enumerate(zip(mine, ref))
                            if a != b), min(len(mine), len(ref)))
                print(f"FAIL {tag}: first diff at {pos:#x} "
                      f"(mine {mine[pos]:#04x} vs ref "
                      f"{ref[pos] if pos < len(ref) else 0:#04x}), "
                      f"len {len(mine)} vs {len(ref)}")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
