"""CASIO standard container header (32 bytes, bitwise-NOT obfuscated).

Shared by all file formats written via the CASIO container: e-Activity
(G1E/G2E/G3E), add-ins, f-keys, pictures, ...

raw layout (before inversion):
    0x00  14B  "USBPower" + subtype bytes
    0x0E   1B  control byte C1 = (FS + 0x41) & 0xFF
    0x0F   1B  0x01 for e-Activity (observed in EactMaker output)
    0x10   4B  file size, big endian
    0x14   1B  control byte C2 = (FS + 0xB8) & 0xFF
    0x15  11B  0xFF filler (becomes 0x00 after inversion is applied to
               the raw bytes EactMaker emits)
"""

SUBTYPE_EACT = b"USBPower" + bytes([0x49, 0x00, 0x10, 0x00, 0x10, 0x00])
SUBTYPE_G1M = b"USBPower" + bytes([0x31, 0x00, 0x10, 0x00, 0x10, 0x00])


def std_header(filesize, subtype=SUBTYPE_EACT, byte15=0x01, oc=None):
    """Build the 32-byte obfuscated standard header for a file of `filesize`."""
    std = bytearray(subtype)
    std += bytes([(filesize + 0x41) & 0xFF, byte15])
    std += filesize.to_bytes(4, "big")
    std += bytes([(filesize + 0xB8) & 0xFF])
    if oc is None:
        std += b"\xff" * 11
    else:
        std += b"\xff" * 9 + oc.to_bytes(2, "big")
    return bytes(~b & 0xFF for b in std)
