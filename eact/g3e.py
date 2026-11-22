"""G3E e-Activity writer (fx-CG / Graph 90+E family).

Same container + body as G2E; the version tuple is
0x00010400 / 0x01040200 and the setup area differs in one byte
(0x2C vs 0x10 at offset 4 — the larger CG screen width in the setup
bitmap). Verified byte-for-byte against EactMaker output for all nine
probe cases — see tests/fixtures/g3e/.
"""

import sys

from ._gxe import build_eact
from .g2e import SETUP_AREA as _G2_SETUP

EXT = ".g3e"
VERSION = (0x00010400, 0x01040200)

SETUP_AREA = _G2_SETUP[:4] + b"\x2c" + _G2_SETUP[5:]


def build_g3e(lines, title="EACT", warn=sys.stderr):
    """lines: list of str (with markup). Returns the .g3e file as bytes."""
    return build_eact(lines, title, VERSION, SETUP_AREA, warn=warn)
