"""e-Activity line encoder: text + EactMaker markup -> Casio bytes.

Supported markup (matches EactMaker semantics):
    ^x, ^{xy}       exponent / superscript zone
    _{xy}           subscript zone
    \\sqrt{x}       square root
    \\frac{a}{b}    fraction
    \\sum{v}{lo}{hi}{expr}
    \\int{lo}{hi}{expr}
    \\mat{a&b}{c&d} matrix
    \\name;         ~460 compatibility functions (see charset.FUNCMAP)
    \\name          glyph + literal name (e.g. \\pi -> <pi>"pi")
    \\\\            literal backslash
Chars not in the Casio charset are dropped (collected in `dropped`).
"""

import string as _string

from .charset import CHARMAP, FUNCMAP, SUBMAP

# func names that take {...} arguments instead of the \name; form
_ARG_FUNCS = {"sqrt", "frac", "sum", "int", "mat"}

# chars allowed in \name (letters first; digits ok inside, e.g. \sup2;)
_NAME_CHARS = set(_string.ascii_letters + _string.digits)


def _ascii(s):
    return s.encode("ascii", "replace")


def _enc_char(c, out, dropped):
    m = CHARMAP.get(c)
    if m is None:
        dropped.append(c)
    else:
        out += m


def encode_line(text, dropped):
    """Encode one eActivity line (str) -> bytes, following EactMaker rules."""
    out = bytearray()
    i, n = 0, len(text)
    while i < n:
        c = text[i]
        if c == "^":
            if i + 1 >= n:                      # caret at EOL: literal
                out += b"\x5e"
                i += 1
            elif text[i + 1] == "{":            # ^{...}
                inner, j = _read_group(text, i + 1)
                if inner is None:               # no closing brace
                    out += b"\xa8\x1a"
                    i += 1
                else:
                    out += b"\xa8\x1a" + encode_line(inner, dropped) + b"\x1b"
                    i = j
            else:                               # ^x : single-char exponent
                out += b"\xa8\x1a"
                _enc_char(text[i + 1], out, dropped)
                out += b"\x1b"
                i += 2
        elif c == "_" and i + 1 < n and text[i + 1] == "{":
            inner, j = _read_group(text, i + 1)
            if inner is None:
                _enc_char(c, out, dropped)
                i += 1
            else:
                for ch in inner:
                    s = SUBMAP.get(ch)
                    if s is None:
                        _enc_char(ch, out, dropped)
                    else:
                        out += s
                i = j
        elif c == "\\":
            j = i + 1
            if j < n and text[j] == "\\":       # \\ -> literal backslash
                out += b"\\"
                i += 2
                continue
            while j < n and text[j] in _NAME_CHARS:
                j += 1
            name = text[i + 1:j]
            if not name:                        # \<nonletter>: \ is dropped
                if j >= n:                      # but a lone \ at EOL stays literal
                    out += b"\\"
                i = j
                continue
            if j < n and text[j] == ";":        # \name; -> glyph or literal
                code = FUNCMAP.get(name)
                out += code if code is not None else b"\\" + _ascii(name) + b";"
                i = j + 1
            elif name == "sqrt" and j < n and text[j] == "{":
                arg, k = _read_group(text, j)
                if arg is None:
                    out += b"\\sqrt"
                    i = j
                else:
                    out += b"\x86\x1d\x1a" + encode_line(arg, dropped) + b"\x1b\x1e"
                    i = k
            elif name == "frac" and j < n and text[j] == "{":
                a, k = _read_group(text, j)
                if a is not None and k < n and text[k] == "{":
                    b, k2 = _read_group(text, k)
                else:
                    b = None
                if a is None or b is None:
                    out += b"\\frac"
                    i = j
                else:
                    out += (b"\xbb\x1d\x1a" + encode_line(a, dropped) + b"\x1b"
                            + b"\x1a" + encode_line(b, dropped) + b"\x1b\x1e")
                    i = k2
            elif name == "sum" and j < n and text[j] == "{":
                args, k = _read_groups(text, j, 4)
                if args is None:
                    out += b"\\sum"
                    i = j
                else:   # {var}{lo}{hi}{expr} emitted as expr, lo, hi, var
                    out += b"\x7f\x29\x1a" + b"\x1c".join(
                        encode_line(args[p], dropped) for p in (3, 1, 2, 0)) + b"\x1b"
                    i = k
            elif name == "int" and j < n and text[j] == "{":
                args, k = _read_groups(text, j, 3)
                if args is None:
                    out += b"\\int"
                    i = j
                else:   # {lo}{hi}{expr} emitted as expr, hi, lo
                    out += b"\x8d\x1a" + b"\x1c".join(
                        encode_line(a, dropped) for a in reversed(args)) + b"\x1b"
                    i = k
            elif name == "mat" and j < n and text[j] == "{":
                rows = []
                k = j
                while k < n and text[k] == "{":
                    arg, k2 = _read_group(text, k)
                    if arg is None:
                        break
                    rows.append(arg)
                    k = k2
                if not rows:
                    out += b"\\mat"
                    i = j
                else:
                    body = bytearray(b"\x7f\x5d\xa4")
                    for row in rows:
                        body += b"\xa4" + b"\x1c".join(
                            encode_line(cell, dropped) for cell in row.split("&")) + b"\xb4"
                    out += body + b"\xb4"
                    i = k
            elif name in _ARG_FUNCS:            # argfunc missing its '{': literal
                out += b"\\" + _ascii(name)
                i = j
            elif name in FUNCMAP and ";" not in text[j:]:
                out += FUNCMAP[name] + _ascii(name)  # \pi -> <pi> + "pi"
                i = j
            else:                               # unknown \name -> literal
                out += b"\\" + _ascii(name)
                i = j
        else:
            _enc_char(c, out, dropped)
            i += 1
    return bytes(out)


def _read_group(text, i):
    """text[i] == '{'; return (inner_str, index_after_'}') with brace nesting."""
    if i >= len(text) or text[i] != "{":
        return None, i
    depth, j = 1, i + 1
    while j < len(text) and depth:
        if text[j] == "{":
            depth += 1
        elif text[j] == "}":
            depth -= 1
        j += 1
    if depth:
        return None, i
    return text[i + 1:j - 1], j


def _read_groups(text, i, count):
    args = []
    for _ in range(count):
        a, i = _read_group(text, i)
        if a is None:
            return None, i
        args.append(a)
    return args, i
