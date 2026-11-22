"""CAT writer — FA-124 "catalog" file holding a Casio BASIC program.

Not an e-Activity: the output is a plain-text .cat containing a generated
pager program that draws the text with \\Text commands (PRGM menu).
Verified against real EactMaker output (tools.planet-casio.com/EactMaker).

Layout:
    %Header Record ... %Data Record
    <fixed pager prologue>
    \\If S=N \\Then [page-1 decorations] \\Text rows \\IfEnd   (per page)
    <fixed nav loop + footer>
    \\@00
    %End

Text rules (probed):
* unsupported characters (including ", ', `, |, tabs) are stripped and
  accented latin characters normalized to ASCII before wrapping
* the filtered document (lines joined by \\n) is wrapped into 22-char
  chunks: if index 22 is a space it breaks there and consumes it;
  otherwise it breaks at the last space in [1..21] (consumed), else
  hard-cuts at 22
* each chunk is split on \\n into display rows (so a \\n at the edge of
  a 22-char chunk naturally produces an empty "" row)
* 9 rows per page
* each row is escaped character-by-character (/ -> \\slash, * -> \\aster,
  $%& _ -> \\@XX, math unicode -> Casio tokens; \\ stays literal)
"""

import sys
import unicodedata

EXT = ".cat"

# ASCII printables dropped silently by EactMaker inside "..." strings
_DROP = set("\"'`|")

# ASCII printables escaped as \@XX hex sequences
_HEX_ESC = {"$": "\\@24", "%": "\\@25", "&": "\\@26", "_": "\\@5F"}

# char -> Casio BASIC token, observed in EactMaker output
_TOKEN = {
    "/": "\\slash", "*": "\\aster", "×": "\\aster", "÷": "\\slash",
    "²": "\\x^2", "→": "\\->", "√": "\\sqrt", "π": "\\Pi", "θ": "\\theta",
    "≤": "\\<=", "≠": "\\<>", "≥": "\\>=",
}


def _escape_char(ch):
    """One source char -> escaped string, or "" if dropped."""
    if ch in _TOKEN:
        return _TOKEN[ch]
    if ch in _HEX_ESC:
        return _HEX_ESC[ch]
    if ch in _DROP:
        return ""
    if 0x20 <= ord(ch) <= 0x7E:
        return ch
    base = unicodedata.normalize("NFKD", ch)
    if base and base[0] not in _DROP and 0x20 <= ord(base[0]) <= 0x7E:
        return base[0]
    return ""


def _escape(text):
    return "".join(_escape_char(ch) for ch in text)


_COLS = 22
_ROWS_PER_PAGE = 9


def _paginate(lines):
    """Filter/normalize chars, wrap at 22 chars, split on \\n, escape, and page."""
    seq = []
    for li, line in enumerate(lines):
        if li > 0:
            seq.append("\n")
        for ch in line:
            esc = _escape_char(ch)
            if esc:
                seq.append(esc)

    chunks = []
    while len(seq) > _COLS:
        if seq[_COLS] == " ":
            cut = _COLS
        else:
            cut = -1
            for i in range(_COLS - 1, 0, -1):
                if seq[i] == " ":
                    cut = i
                    break
        if cut > 0:
            chunks.append(seq[:cut])
            seq = seq[cut + 1:]
        else:
            chunks.append(seq[:_COLS])
            seq = seq[_COLS:]
    chunks.append(seq)

    rows = []
    for chunk in chunks:
        cur = []
        for tok in chunk:
            if tok == "\n":
                rows.append("".join(cur))
                cur = []
            else:
                cur.append(tok)
        rows.append("".join(cur))
    return [rows[i:i + _ROWS_PER_PAGE] for i in range(0, len(rows), _ROWS_PER_PAGE)]


_PROLOGUE = [
    "\\ViewWindow 1,127,0,1,63,0",
    "1\\->S",
    "{M}\\->M",
    "\\AxesOff",
    "\\PxlOff 63,127",
    "\\Do",
    "\\Cls",
    "\\F-Line 115,59,126,59",
    "\\F-Line 115,59,113,56",
    "\\F-Line 113,56,113,34",
    "\\F-Line 113,34,126,34",
    "\\Text 8,119,S",
    '\\Text 16,115," OF"',
    "\\Text 24,119,M",
]

# drawn on page 1 only (even single-page files carry the "OR" block)
_PAGE1_DECO = [
    "\\F-Line 121,30,119,28",
    "\\F-Line 119,28,123,28",
    "\\F-Line 123,28,121,30",
    '\\Text 39,118,"OR"',
    "\\F-Line 119,17,121,15",
    "\\F-Line 121,15,123,17",
    "\\F-Line 123,17,119,17",
]


def _epilogue(pages):
    return [
        "\\PxlOff 63,127",
        "\\Do",
        "\\Getkey",
        "\\LpWhile (\\Ans\\<>28\\ And \\Ans\\<>37\\ And \\Ans\\<>47)",
        "\\If \\Ans=28\\ And S>1",
        "\\Then S-1\\->S",
        "\\IfEnd",
        f"\\If \\Ans=37\\ And S<{pages}",
        "\\Then S+1\\->S",
        "\\IfEnd",
        "\\LpWhile \\Ans\\<>47",
        "\\ClrGraph",
        "\\AxesOn",
        "\\@00",
    ]


def _render(lines, title):
    pages = _paginate(lines)
    body = [l.replace("{M}", str(len(pages))) for l in _PROLOGUE]
    for i, page in enumerate(pages, 1):
        body.append(f"\\If S={i}")
        body.append("\\Then ")
        if i == 1:
            body += _PAGE1_DECO
        for j, row in enumerate(page):
            body.append(f'\\Text {1 + 6 * j},1,"{row}"')
        body.append("\\IfEnd")
    body += _epilogue(len(pages))
    return "\r\n".join([
        "%Header Record",
        "Format:TXT",
        "Communication SW:0",
        "Data Type:PG",
        "Capacity:{CAP}",
        f"File Name:{title[:8]}",
        "Group Name:",
        "Password:",
        "Option1:NL",
        "Option2:",
        "Option3:",
        "Option4:",
        "%Data Record",
        *body,
        "%End",
    ])


def build_cat(lines, title="EACT", warn=sys.stderr):
    """lines: list of str. Returns the .cat file as bytes (CRLF text)."""
    text = _render(lines, title)
    # capacity = size - (408 + title len + extra capacity digits); the
    # self-reference converges in <=2 passes.
    overhead = 408 + len(title[:8])
    cap = 0
    for _ in range(3):
        rendered = text.replace("{CAP}", str(cap))
        new_cap = len(rendered) - overhead - max(0, len(str(cap)) - 3)
        if new_cap == cap:
            break
        cap = new_cap
    return rendered.encode("utf-8")
