"""G2E e-Activity writer (fx-9860G family, OS 2.x; Graph 35+E II/75/85/95).

Byte-compatible with EactMaker output — see tests/fixtures/g2e/.
Structure notes in _gxe.py.
"""

import sys

from ._gxe import build_eact

EXT = ".g2e"

# setup-area template lifted from a real EactMaker-produced .g2e
# (4 zeros + 16-byte setup bitmap + 19 data bytes + 1 pad + 16 trailing zeros)
SETUP_AREA = bytes.fromhex(
    "00000000"
    "1000142a3f02c0000000283000000000"
    "0102010101030101010101010101010101010000"
    "00000000000000000000000000000000"
)
assert len(SETUP_AREA) == 0x38

VERSION = (0x00010200, 0x02020201)


def build_g2e(lines, title="EACT", warn=sys.stderr):
    """lines: list of str (with markup). Returns the .g2e file as bytes."""
    return build_eact(lines, title, VERSION, SETUP_AREA, warn=warn)
