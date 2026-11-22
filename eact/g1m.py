"""G1M writer — fx-9860G main memory archive containing a Casio BASIC pager program.

Wraps the input text into a runnable Casio BASIC program item (group PROGRAM,
directory system, type 0x01) inside a standard USBPower\\x31\\0\\x10\\0\\x10\\0 main
memory archive, following Cahute's mainmem documentation and observed FA-124 /
fx-9860G .g1m files.
"""

import sys
import unicodedata

from .charset import CHARMAP
from .container import SUBTYPE_G1M, std_header
from .markup import _ascii

EXT = ".g1m"

_COLS = 22
_ROWS_PER_PAGE = 9


def _encode_str(text, dropped):
    """Encode a display row for a Casio BASIC \"...\" string using CHARMAP."""
    out = bytearray()
    for ch in text:
        if ch == '"':
            ch = "'"
        b = CHARMAP.get(ch)
        if b is None:
            base = unicodedata.normalize("NFKD", ch)
            if base:
                b = CHARMAP.get(base[0])
        if b is None:
            dropped.append(ch)
        else:
            out += b
    return bytes(out)


def _wrap_line(text):
    """Word-wrap a single source line to <= _COLS characters."""
    if len(text) <= _COLS:
        return [text]
    out = []
    s = text
    while len(s) > _COLS:
        if s[_COLS] == " ":
            cut = _COLS
        else:
            cut = s.rfind(" ", 0, _COLS)
        if cut > 0:
            out.append(s[:cut])
            s = s[cut + 1:]
        else:
            out.append(s[:_COLS])
            s = s[_COLS:]
    out.append(s)
    return out


def _paginate(lines, dropped):
    rows = []
    for raw in lines:
        for chunk in _wrap_line(raw):
            rows.append(_encode_str(chunk, dropped))
    if not rows:
        rows = [b""]
    return [rows[i:i + _ROWS_PER_PAGE] for i in range(0, len(rows), _ROWS_PER_PAGE)]


def _compile_pager(pages):
    m = len(pages)
    mb = str(m).encode("ascii")
    out = bytearray()

    # prologue
    out += b"\xeb1,127,0,1,63,0\x0d"          # ViewWindow 1,127,0,1,63,0
    out += b"1\x0eS\x0d"                       # 1->S
    out += mb + b"\x0eM\x0d"                   # M->M
    out += b"\xf7\xd2\x0d"                     # AxesOff
    out += b"\xf7\xac63,127\x0d"               # PxlOff 63,127
    out += b"\xf7\x0a\x0d"                     # Do
    out += b"\xd1\x0d"                         # Cls
    for coords in ("115,59,126,59", "115,59,113,56",
                   "113,56,113,34", "113,34,126,34"):
        out += b"\xf7\xa7" + coords.encode("ascii") + b"\x0d"
    out += b"\xf7\xa58,119,S\x0d"              # Text 8,119,S
    out += b'\xf7\xa516,115," OF"\x0d'         # Text 16,115," OF"
    out += b"\xf7\xa524,119,M\x0d"             # Text 24,119,M

    # page blocks
    for i, page in enumerate(pages, 1):
        out += b"\xf7\x00S=" + str(i).encode("ascii") + b"\x0d\xf7\x01"
        if i == 1:
            for coords in ("121,30,119,28", "119,28,123,28", "123,28,121,30"):
                out += b"\xf7\xa7" + coords.encode("ascii") + b"\x0d"
            out += b'\xf7\xa539,118,"OR"\x0d'
            for coords in ("119,17,121,15", "121,15,123,17", "123,17,119,17"):
                out += b"\xf7\xa7" + coords.encode("ascii") + b"\x0d"
        for j, row in enumerate(page):
            out += b"\xf7\xa5" + f"{1 + 6 * j},1,".encode("ascii")
            out += b'"' + row + b'"\x0d'
        out += b"\xf7\x03\x0d"                 # IfEnd

    # nav epilogue
    out += b"\xf7\xac63,127\x0d"               # PxlOff 63,127
    out += b"\xf7\x0a\x0d"                     # Do
    out += b"\x7f\x8f\x0d"                     # Getkey
    out += b"\xf7\x0b(\xc0\x1128\x7f\xb0\xc0\x1137\x7f\xb0\xc0\x1147)\x0d"
    out += b"\xf7\x00\xc0=28\x7f\xb0S>1\x0d\xf7\x01S\x991\x0eS\x0d\xf7\x03\x0d"
    out += b"\xf7\x00\xc0=37\x7f\xb0S<" + mb + b"\x0d\xf7\x01S\x891\x0eS\x0d\xf7\x03\x0d"
    out += b"\xf7\x0b\xc0\x1147\x0d"           # LpWhile Ans<>47
    out += b"\xf7\x19\x0d"                     # ClrGraph
    out += b"\xf7\xc2\x0d"                     # AxesOn
    return bytes(out)


def build_g1m(lines, title="EACT", warn=sys.stderr):
    """Build a complete .g1m file (bytes) holding a runnable pager program."""
    dropped = []
    pages = _paginate(lines, dropped)
    if dropped and warn is not None:
        uniq = "".join(sorted(set(dropped)))
        print(f"warning: {len(dropped)} char(s) not in the Casio charset were "
              f"dropped: {uniq!r}", file=warn)

    prog = _compile_pager(pages)
    raw_item = b"\x00" * 10 + prog
    pad = 4 - (len(raw_item) % 4)
    item_body = raw_item + b"\x00" * pad

    group_hdr = b"PROGRAM".ljust(16, b"\x00") + (1).to_bytes(4, "big")
    file_hdr = (
        b"system\x00\x00"
        + _ascii(title[:8]).ljust(8, b"\x00")
        + b"\x01"
        + len(item_body).to_bytes(4, "big")
        + b"\x00\x00\x00"
    )
    total_size = 32 + len(group_hdr) + len(file_hdr) + len(item_body)
    return std_header(total_size, subtype=SUBTYPE_G1M, oc=1) + group_hdr + file_hdr + item_body
