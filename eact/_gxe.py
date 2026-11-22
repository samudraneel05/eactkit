"""Shared e-Activity body builder for the G1E/G2E/G3E family.

All three formats are the same CASIO container + "@EACT" body; they
differ only in the 8-byte version tuple at 0x28 and (for G3E) one
setup-area byte. Verified byte-for-byte against EactMaker output for
all nine probe cases in tests/cases.py (full charset, all markup,
all 461 compatibility functions).

Layout (from Simon Lothar's docs + observed EactMaker output):

    0x00  32B  standard header (container.std_header)
    0x20  16B  filesize | LS | version tuple (per format)
    0x30  LS   setup area (template lifted from real EactMaker output)
      +   40B  "@EACT" 00000001 | FS-0x40-LS | "EACT1" 0x14 |
               FS-0x54-LS | 0xD4000066 | line count
      +   4*L  line directory: (type << 24) | offset, offsets relative to
               the line-count field; first entry type 0x07 (heading),
               text lines 0x81
      +   4    zero terminator
      +   ...  zero-terminated, 4-aligned line payloads
"""

import struct
import sys

from .container import std_header
from .markup import _ascii, encode_line


def _align4(n):
    return (n + 3) & ~3


def build_eact(lines, title, versions, setup_area, warn=sys.stderr):
    """Build a complete .g1e/.g2e/.g3e file as bytes.

    lines:       list of str (with markup)
    title:       eAct title, <= 8 chars
    versions:    (u32, u32) written at 0x28
    setup_area:  bytes, length = LS field at 0x24
    """
    enc_lines = [b"======" + _ascii(title[:8]).ljust(8, b" ") + b"======="]
    dropped = []
    for t in lines:
        enc_lines.append(encode_line(t, dropped))
    if dropped and warn is not None:
        uniq = "".join(sorted(set(dropped)))
        print(f"warning: {len(dropped)} char(s) not in the Casio charset were "
              f"dropped: {uniq!r}", file=warn)

    descriptors = []
    blobs = []
    lc = len(enc_lines)
    off = (lc + 2) * 4
    for i, data in enumerate(enc_lines):
        etype = 0x07 if i == 0 else 0x81
        descriptors.append(bytes([etype]) + off.to_bytes(3, "big"))
        blob = data + b"\x00"
        blob += b"\x00" * (_align4(len(blob)) - len(blob))
        blobs.append(blob)
        off += len(blob)

    LS = len(setup_area)
    filesize = 0x20 + 0x10 + LS + 0x28 + 4 * lc + 4 + sum(map(len, blobs))

    out = bytearray(std_header(filesize))
    out += struct.pack(">III", filesize, LS, versions[0])
    out += versions[1].to_bytes(4, "big")
    out += setup_area
    out += b"@EACT\x00\x00\x00"
    out += struct.pack(">II", 1, filesize - 0x40 - LS)
    out += b"EACT1\x00\x00\x00"
    out += struct.pack(">III", 0x14, filesize - 0x54 - LS, 0xD4000066)
    out += struct.pack(">I", lc)
    for d in descriptors:
        out += d
    out += b"\x00" * 4
    for b in blobs:
        out += b
    assert len(out) == filesize
    return bytes(out)
