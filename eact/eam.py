""".eam — EactMaker's "save for later editing" interchange format.

Documented by Cahute (topics/file-formats/eact-maker.html):
    destination_format  0x1E  title  0x1E  additional_data  0x1E  contents
all fields UTF-8. Saved as e.g. `notes.g2e.eam`.
"""

from collections import namedtuple

SEP = "\x1e"

Eam = namedtuple("Eam", "fmt title extra contents")


def build_eam(contents, dest="g2e", title="EACT", extra=""):
    """Return the .eam file body as bytes."""
    return (dest + SEP + title + SEP + extra + SEP + contents).encode("utf-8")


def load_eam(data):
    """Parse a .eam file (bytes or str). Returns an Eam namedtuple."""
    if isinstance(data, bytes):
        data = data.decode("utf-8")
    fmt, title, extra, contents = data.split(SEP, 3)
    return Eam(fmt, title, extra, contents)
