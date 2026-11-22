"""eact command line interface."""

import argparse
import os
import sys

from . import FORMATS
from .eam import build_eam, load_eam


def main(argv=None):
    ap = argparse.ArgumentParser(
        prog="eact",
        description="convert a text file into a Casio e-Activity file")
    ap.add_argument("input", help="UTF-8 text or .eam file ('-' for stdin)")
    ap.add_argument("-f", "--format", choices=sorted(FORMATS),
                    help="output format (default: g2e, or the .eam's own)")
    ap.add_argument("-o", "--output", help="output path (default: input name + ext)")
    ap.add_argument("-t", "--title", help="eAct title, <=8 chars (default: file name)")
    ap.add_argument("--eam", action="store_true",
                    help="also write a .eam source file next to the output")
    args = ap.parse_args(argv)

    eam = None
    if args.input == "-":
        text = sys.stdin.read()
        default_title = "EACT"
    else:
        with open(args.input, encoding="utf-8") as f:
            text = f.read()
        base = os.path.splitext(os.path.basename(args.input))[0]
        if args.input.lower().endswith(".eam"):
            eam = load_eam(text)
            text = eam.contents
            base = os.path.splitext(base)[0] or "eact"
        default_title = base or "EACT"
    title = (args.title or (eam.title if eam else default_title))[:8]

    fmt_name = args.format or (eam.fmt if eam else "g2e")
    fmt = FORMATS[fmt_name]
    out_path = args.output or args.input
    if args.input == "-":
        out_path = "eact"
    elif out_path.lower().endswith(".eam"):
        out_path = os.path.splitext(out_path)[0]
    if not out_path.lower().endswith(fmt.EXT):
        out_path = os.path.splitext(out_path)[0] + fmt.EXT

    lines = text.replace("\r\n", "\n").replace("\r", "\n").split("\n")
    data = fmt.build(lines, title)

    with open(out_path, "wb") as f:
        f.write(data)
    print(f"wrote {out_path} ({len(data)} bytes, {len(lines)} lines)")

    if args.eam:
        eam_path = out_path + ".eam"
        with open(eam_path, "wb") as f:
            f.write(build_eam(text, dest=fmt_name, title=title))
        print(f"wrote {eam_path}")


if __name__ == "__main__":
    main()
