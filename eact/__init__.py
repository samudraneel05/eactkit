"""eact — generate Casio e-Activity files from text + markup, offline.

Byte-compatible with output of EactMaker
(https://tools.planet-casio.com/EactMaker/) — clean-room
reimplementation from public format documentation (Simon Lothar,
Cahute) and observed outputs. Not affiliated with CASIO,
Planète Casio, or Casiopeia.

    >>> import eact
    >>> data = eact.convert(["hello", "x^{2}+\\frac{1}{x}"], fmt="g2e",
    ...                     title="NOTES")
    >>> eact.write("notes.txt", fmt="g2e", out="notes.g2e")
"""

from . import cat, g1e, g1m, g2e, g3e
from .eam import build_eam, load_eam
from .markup import encode_line

__version__ = "0.1.0"


class _Fmt:
    def __init__(self, ext, build):
        self.EXT = ext
        self.build = build


FORMATS = {
    "g2e": _Fmt(g2e.EXT, g2e.build_g2e),
    "g1e": _Fmt(g1e.EXT, g1e.build_g1e),
    "g3e": _Fmt(g3e.EXT, g3e.build_g3e),
    "cat": _Fmt(cat.EXT, cat.build_cat),
    "g1m": _Fmt(g1m.EXT, g1m.build_g1m),
}


def convert(lines, fmt="g2e", title="EACT", warn=None):
    """Encode a list of text lines into an e-Activity file (bytes)."""
    return FORMATS[fmt].build(list(lines), title, warn=warn)


def write(path_or_text, fmt="g2e", out=None, title="EACT"):
    """Read a UTF-8 text file and write the e-Activity file. Returns out path."""
    with open(path_or_text, encoding="utf-8") as f:
        text = f.read()
    lines = text.replace("\r\n", "\n").replace("\r", "\n").split("\n")
    data = convert(lines, fmt=fmt, title=title)
    if out is None:
        import os
        out = os.path.splitext(path_or_text)[0] + FORMATS[fmt].EXT
    with open(out, "wb") as f:
        f.write(data)
    return out
