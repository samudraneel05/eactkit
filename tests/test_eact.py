"""eact test suite — stdlib unittest, no dependencies.

    python3 -m unittest discover -s tests -v
    python3 tests/test_eact.py
"""

import contextlib
import io
import os
import sys
import re
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.dirname(__file__))

import eact
from eact import cat, container, markup
from eact.eam import SEP, build_eam, load_eam
from cases import CASES

FIXTURES = os.path.join(os.path.dirname(__file__), "fixtures")
FORMATS = ("g1e", "g2e", "g3e")


def silent(lines, fmt="g2e", title="EACT"):
    return eact.convert(lines, fmt=fmt, title=title, warn=None)


class TestFixtures(unittest.TestCase):
    """Byte-exact regression against real EactMaker output, all formats."""

    def test_all_fixtures(self):
        for fmt in FORMATS:
            for fname, title, lines in CASES:
                ref_path = os.path.join(
                    FIXTURES, fmt, fname.replace(".g2e", f".{fmt}"))
                with self.subTest(fmt=fmt, case=fname):
                    with open(ref_path, "rb") as f:
                        ref = f.read()
                    self.assertEqual(silent(list(lines), fmt, title), ref)


class TestContainer(unittest.TestCase):
    def test_header_is_32_bytes_inverted(self):
        h = container.std_header(0x1234)
        self.assertEqual(len(h), 32)
        raw = bytes(~b & 0xFF for b in h)  # inversion is its own inverse
        self.assertEqual(raw[:14], container.SUBTYPE_EACT)
        self.assertEqual(int.from_bytes(raw[0x10:0x14], "big"), 0x1234)
        self.assertEqual(raw[0x0E], (0x1234 + 0x41) & 0xFF)
        self.assertEqual(raw[0x14], (0x1234 + 0xB8) & 0xFF)
        self.assertEqual(raw[0x0F], 0x01)
        self.assertEqual(raw[0x15:], b"\xFF" * 11)

    def test_header_size_fields_track_filesize(self):
        for fs in (0x100, 0x10C, 0xBEEF):
            raw = bytes(~b & 0xFF for b in container.std_header(fs))
            self.assertEqual(int.from_bytes(raw[0x10:0x14], "big"), fs)


class TestMarkup(unittest.TestCase):
    def enc(self, s):
        dropped = []
        out = markup.encode_line(s, dropped)
        return out, dropped

    def test_ascii_passthrough(self):
        out, dropped = self.enc("hello world 123")
        self.assertEqual(out, b"hello world 123")
        self.assertEqual(dropped, [])

    def test_casio_char_plus(self):
        # '+' maps to Casio byte 0x89, not ASCII 0x2B (observed in TEST.g2e)
        out, _ = self.enc("a+b")
        self.assertEqual(out, b"a\x89b")

    def test_unsupported_char_dropped_and_reported(self):
        out, dropped = self.enc("a∛b")
        self.assertEqual(out, b"ab")
        self.assertEqual(dropped, ["∛"])

    def test_superscript_zone(self):
        # x^{2}: 'x' then a superscript-zone byte sequence
        out, _ = self.enc("x^{2}")
        self.assertTrue(out.startswith(b"x"), out)
        self.assertNotEqual(out, b"x^{2}")

    def test_func_name_without_semicolon_is_literal(self):
        out, _ = self.enc("\\theta sans ;")
        self.assertTrue(out.startswith(b"\\theta"), out)

    def test_double_backslash(self):
        out, _ = self.enc("\\\\")
        self.assertEqual(out, b"\\")


class TestEam(unittest.TestCase):
    def test_structure(self):
        body = build_eam("line1\nline2", dest="g3e", title="NOTES")
        parts = body.decode("utf-8").split(SEP)
        self.assertEqual(parts[0], "g3e")
        self.assertEqual(parts[1], "NOTES")
        self.assertEqual(parts[2], "")
        self.assertEqual(parts[3], "line1\nline2")

    def test_utf8_roundtrip(self):
        body = build_eam("x^{2} + π", dest="g2e", title="T")
        self.assertEqual(body.decode("utf-8").split(SEP)[3], "x^{2} + π")

    def test_load_eam_bytes_and_str(self):
        raw = build_eam("a\nb", dest="cat", title="NOTES", extra="pw")
        for inp in (raw, raw.decode("utf-8")):
            parsed = load_eam(inp)
            self.assertEqual(parsed.fmt, "cat")
            self.assertEqual(parsed.title, "NOTES")
            self.assertEqual(parsed.extra, "pw")
            self.assertEqual(parsed.contents, "a\nb")


class TestCat(unittest.TestCase):
    def rows(self, lines, title="TEST"):
        data = eact.convert(lines, fmt="cat", title=title, warn=None)
        return [r.decode("utf-8") for r in re.findall(rb'\\Text \d+,1,"([^"]*)"', data)]

    def test_basic_wrapping_and_crlf(self):
        data = eact.convert(["Hello world", "This is a test", "of the cat format"], fmt="cat", title="NOTES", warn=None)
        self.assertIn(b"\r\n", data)
        self.assertNotIn(b"\n", data.replace(b"\r\n", b""))
        self.assertEqual(
            self.rows(["Hello world", "This is a test", "of the cat format"]),
            ["Hello world", "This is a", "test", "of the cat format"],
        )

    def test_boundary_space_and_leading_space(self):
        self.assertEqual(self.rows(["a" * 22 + " bbbbb"]), ["a" * 22, "bbbbb"])
        self.assertEqual(self.rows(["a" * 21 + " bbbbb"]), ["a" * 21, "bbbbb"])
        self.assertEqual(self.rows(["a" * 23 + " bbbbb"]), ["a" * 22, "a bbbbb"])
        self.assertEqual(self.rows([" " + "a" * 25]), [" " + "a" * 21, "a" * 4])

    def test_edge_lengths_and_empty_lines(self):
        self.assertEqual(
            self.rows(["a" * 21, "b" * 22, "c" * 23, "done"]),
            ["a" * 21, "", "b" * 22, "", "c" * 21, "cc", "done"],
        )
        self.assertEqual(
            self.rows(["first", "", "", "second", "", "third"]),
            ["first", "", "", "second", "", "third"],
        )

    def test_escaped_tokens_and_literal_backslash(self):
        self.assertEqual(
            self.rows(["slash a/b", "percent %", "and under_score", "back\\slash"]),
            ["slash a\\slashb", "percent", "\\@25", "and", "under\\@5Fscore", "back\\slash"],
        )
        self.assertEqual(
            self.rows(["slash a/b", "percent %", "and_under_score", "back\\slash"]),
            ["slash a\\slashb", "percent", "\\@25", "and\\@5Funder\\@5Fscore", "back", "\\slash"],
        )

    def test_dropped_chars_stripped_before_wrap_and_unicode(self):
        self.assertEqual(
            self.rows(["tab\there", "unicode éµ€£", 'a"\'`|b']),
            ["tabhere", "unicode e", "ab"],
        )
        self.assertEqual(
            self.rows(["tab\there", "unicode éµ€£", 'a"\'`|b', "plain"]),
            ["tabhere", "unicode", "e", "ab", "plain"],
        )
        # dropped chars do not count toward the 22-char wrap boundary
        self.assertEqual(self.rows(["a" * 20 + '"x']), ["a" * 20 + "x"])
        self.assertEqual(self.rows(["a" * 20 + "\tx"]), ["a" * 20 + "x"])
        self.assertEqual(self.rows(["a" * 20 + "µx"]), ["a" * 20 + "x"])

    def test_math_tokens_vs_literal_ascii(self):
        self.assertEqual(
            self.rows(["x=sqrt(2)+1/3", "y <= 5 and z >= 2", "theta and pi"]),
            ["x=sqrt(2)+1\\slash3", "y <= 5", "and z >= 2", "theta and", "pi"],
        )
        self.assertEqual(
            self.rows(["!#$%&<=>?@≤≠≥*+-~:;[],", ".{}()", "²→√πθ", "", "_a/b\\cq"]),
            ["!#\\@24\\@25\\@26<=>?@\\<=\\<>\\>=\\aster+-~:;[],", "", ".{}()", "\\x^2\\->\\sqrt\\Pi\\theta", "", "\\@5Fa\\slashb\\cq"],
        )

    def test_multipage_pagination(self):
        lines = [f"line {i} of many" for i in range(1, 25)]
        data = eact.convert(lines, fmt="cat", title="PAGES", warn=None).decode("utf-8")
        rows = [r for r in re.findall(r'\\Text \d+,1,"([^"]*)"', data)]
        self.assertEqual(len(rows), 46)
        self.assertEqual(rows[0], "line 1 of many")
        self.assertEqual(rows[1:3], ["line 2", "of many"])
        self.assertEqual(rows[3:5], ["line 3 of", "many"])
        self.assertEqual(rows[-1], "line 24 of many")
        self.assertIn("6\\->M", data)
        self.assertIn("\\If S=6", data)
        self.assertIn("\\If \\Ans=37\\ And S<6", data)


class TestG1m(unittest.TestCase):
    def _unpack(self, data):
        hdr = bytes(~b & 0xFF for b in data[:32])
        grp = data[32:52]
        fil = data[52:76]
        body = data[76:]
        return hdr, grp, fil, body

    def test_container_and_item_headers(self):
        data = eact.convert(["hello world", "line 2"], fmt="g1m", title="MYNOTES", warn=None)
        hdr, grp, fil, body = self._unpack(data)
        self.assertEqual(hdr[:14], container.SUBTYPE_G1M)
        self.assertEqual(int.from_bytes(hdr[0x10:0x14], "big"), len(data))
        self.assertEqual(hdr[0x0E], (len(data) + 0x41) & 0xFF)
        self.assertEqual(hdr[0x14], (len(data) + 0xB8) & 0xFF)
        self.assertEqual(int.from_bytes(hdr[0x1E:0x20], "big"), 1)

        self.assertEqual(grp[:16], b"PROGRAM".ljust(16, b"\x00"))
        self.assertEqual(int.from_bytes(grp[16:20], "big"), 1)

        self.assertEqual(fil[:8], b"system\x00\x00")
        self.assertEqual(fil[8:16], b"MYNOTES\x00")
        self.assertEqual(fil[16], 0x01)
        fl = int.from_bytes(fil[17:21], "big")
        self.assertEqual(fl, len(body))
        self.assertEqual(fl % 4, 0)
        self.assertEqual(fil[21:24], b"\x00\x00\x00")
        self.assertEqual(body[:10], b"\x00" * 10)
        self.assertTrue(body.endswith(b"\x00"))

    def test_opcodes_strings_and_charset(self):
        data = eact.convert(['say "hi"', "x² + √π"], fmt="g1m", title="TOOLONGTITLE", warn=None)
        _, _, fil, body = self._unpack(data)
        self.assertEqual(fil[8:16], b"TOOLONGT")
        prog = body[10:].rstrip(b"\x00")
        self.assertIn(b"\xeb1,127,0,1,63,0\x0d", prog)
        self.assertIn(b"\xf7\xa51,1,\"say 'hi'\"\x0d", prog)
        self.assertIn(b"\x7f\x8f\x0d", prog)
        self.assertIn(b"\xf7\x19\x0d\xf7\xc2\x0d", prog)
        # Casio charset bytes for ², +, √, π
        from eact.charset import CHARMAP
        self.assertIn(CHARMAP["²"], prog)
        self.assertIn(CHARMAP["+"], prog)
        self.assertIn(CHARMAP["√"], prog)
        self.assertIn(CHARMAP["π"], prog)

    def test_multipage_and_warn(self):
        buf = io.StringIO()
        lines = [f"line {i}" for i in range(1, 20)] + ["bad ∛"]
        data = eact.convert(lines, fmt="g1m", title="P", warn=buf)
        self.assertIn("∛", buf.getvalue())
        prog = data[86:]
        # 20 lines -> 3 pages (9 + 9 + 2)
        self.assertIn(b"3\x0eM\x0d", prog)
        self.assertIn(b"\xf7\x00S=3\x0d\xf7\x01", prog)
        self.assertIn(b"S<3\x0d", prog)


class TestApi(unittest.TestCase):
    def test_format_dispatch_and_ext(self):
        self.assertEqual(eact.FORMATS["g2e"].EXT, ".g2e")
        self.assertEqual(eact.FORMATS["g1e"].EXT, ".g1e")
        self.assertEqual(eact.FORMATS["g3e"].EXT, ".g3e")
        self.assertEqual(eact.FORMATS["cat"].EXT, ".cat")
        self.assertEqual(eact.FORMATS["g1m"].EXT, ".g1m")

    def test_formats_share_charset(self):
        # same payload bytes across formats (only header/version differ)
        outs = {f: silent(["abc"], f) for f in FORMATS}
        for f in FORMATS:
            self.assertEqual(len(outs[f]), len(outs["g2e"]))

    def test_title_truncated_to_8(self):
        data = silent(["x"], title="TOOLONGTITLE")
        self.assertIn(b"======TOOLONGT=======", data)

    def test_title_padded_to_8(self):
        data = silent(["x"], title="TEST")
        self.assertIn(b"======TEST    =======", data)

    def test_warn_stream_receives_drops(self):
        buf = io.StringIO()
        eact.convert(["ok ∛"], fmt="g2e", title="T", warn=buf)
        self.assertIn("∛", buf.getvalue())

    def test_warn_none_silent(self):
        # must not raise or print
        with contextlib.redirect_stderr(io.StringIO()) as err:
            silent(["ok ∛"])
        self.assertEqual(err.getvalue(), "")


class TestFileStructure(unittest.TestCase):
    def test_declared_filesize_matches_length(self):
        data = silent(["a", "b", "", "c"])
        raw = bytes(~b & 0xFF for b in data[:32])
        self.assertEqual(int.from_bytes(raw[0x10:0x14], "big"), len(data))
        # body size field at 0x20 mirrors it
        self.assertEqual(int.from_bytes(data[0x20:0x24], "big"), len(data))

    def test_body_markers(self):
        data = silent(["hello"])
        self.assertIn(b"@EACT", data)
        self.assertIn(b"EACT1", data)
        self.assertIn(b"USBPower", bytes(~b & 0xFF for b in data[:32]))

    def test_line_count_and_types(self):
        lines = ["one", "two", "three"]
        data = silent(lines)
        lc = int.from_bytes(data[0x8C:0x90], "big")
        self.assertEqual(lc, len(lines) + 1)  # + heading
        self.assertEqual(data[0x90], 0x07)    # heading type
        self.assertEqual(data[0x94], 0x81)    # text line type


if __name__ == "__main__":
    unittest.main()
