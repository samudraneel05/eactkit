"""G1E e-Activity writer (older monochrome fx models, pre-OS 2.x).

Identical container + body + setup area as G2E; only the version tuple
differs: 0x00010100 and 0x5061636B ("Pack"), observed in EactMaker
output. Byte-compatible — see tests/fixtures/g1e/.
"""

import sys

from ._gxe import build_eact
from .g2e import SETUP_AREA

EXT = ".g1e"
VERSION = (0x00010100, 0x5061636B)  # "Pack"


def build_g1e(lines, title="EACT", warn=sys.stderr):
    """lines: list of str (with markup). Returns the .g1e file as bytes."""
    return build_eact(lines, title, VERSION, SETUP_AREA, warn=warn)
