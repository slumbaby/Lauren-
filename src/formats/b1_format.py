"""B1 v1.0 binary file format implementation."""
from dataclasses import dataclass
from pathlib import Path
import struct, zlib

MAGIC = b"B1"
RAW, TEXT, UINT, COMPRESSED, NESTED_B1, CRC32, METADATA, REFERENCE = range(1, 9)

def pack_bits(bits):
    if any(c not in "01" for c in bits):
        raise ValueError("bits must contain only 0 and 1")
    out = bytearray((len(bits)+7)//8)
    for i, c in enumerate(bits):
        if c == "1": out[i//8] |= 1 << (7-i%8)
    return bytes(out)

def unpack_bits(data, count):
    return "".join(str((data[i//8] >> (7-i%8)) & 1) for i in range(count))

@dataclass
class Block:
    type: int
    data: bytes
    bit_count: int
    flags: int = 0

    @classmethod
    def bits(cls, bits, type=RAW, flags=0):
        return cls(type, pack_bits(bits), len(bits), flags)

    @classmethod
    def text(cls, text, flags=0):
        b = text.encode("utf-8")
        return cls(TEXT, b, len(b)*8, flags)

    def encode(self):
        expected = (self.bit_count+7)//8
        if len(self.data) != expected:
            raise ValueError("payload length does not match bit_count")
        return struct.pack(">BBI", self.type, self.flags, self.bit_count) + self.data

    @classmethod
    def decode(cls, blob, offset):
        if offset+6 > len(blob): raise ValueError("truncated block header")
        t, f, n = struct.unpack_from(">BBI", blob, offset)
        offset += 6
        size = (n+7)//8
        if offset+size > len(blob): raise ValueError("truncated payload")
        return cls(t, blob[offset:offset+size], n, f), offset+size

@dataclass
class B1File:
    blocks: list

    def encode(self, crc=False):
        blocks = list(self.blocks)
        count = len(blocks) + int(crc)
        blob = MAGIC + struct.pack(">I", count) + b"".join(b.encode() for b in blocks)
        if crc:
            value = zlib.crc32(blob) & 0xffffffff
            blocks.append(Block(CRC32, struct.pack(">I", value), 32))
            blob += blocks[-1].encode()
        return blob

    def write(self, filename, crc=False):
        Path(filename).write_bytes(self.encode(crc))

    @classmethod
    def decode(cls, blob, verify_crc=True):
        if blob[:2] != MAGIC or len(blob) < 6: raise ValueError("invalid B1 file")
        count = struct.unpack_from(">I", blob, 2)[0]
        off, blocks = 6, []
        for _ in range(count):
            b, off = Block.decode(blob, off); blocks.append(b)
        if off != len(blob): raise ValueError("unexpected trailing bytes")
        obj = cls(blocks)
        if verify_crc:
            obj.verify_crc(blob)
        return obj

    @classmethod
    def read(cls, filename, verify_crc=True):
        return cls.decode(Path(filename).read_bytes(), verify_crc)

    def verify_crc(self, original=None):
        crc_blocks = [b for b in self.blocks if b.type == CRC32]
        if not crc_blocks: return None
        if len(crc_blocks) != 1: raise ValueError("multiple CRC blocks")
        i = self.blocks.index(crc_blocks[0])
        if original is None:
            raise ValueError("original bytes required for CRC verification")
        before_crc = original[:len(original)-10]  # CRC block header (6) + 4-byte CRC
        actual = struct.unpack(">I", crc_blocks[0].data)[0]
        expected = zlib.crc32(before_crc) & 0xffffffff
        if actual != expected: raise ValueError("CRC mismatch")
        return True

    def describe(self):
        return "\n".join(
            [f"B1 v1.0 — {len(self.blocks)} blocks"] +
            [f"[{i}] type=0x{b.type:02X}, flags=0x{b.flags:02X}, "
             f"bits={b.bit_count}, bytes={len(b.data)}"
             for i,b in enumerate(self.blocks)]
        )

def make_layer(inner, flags=0):
    blob = inner.encode()
    return Block(NESTED_B1, blob, len(blob)*8, flags)

def read_layer(block):
    if block.type != NESTED_B1: raise ValueError("not a nested B1 block")
    return B1File.decode(block.data)

if __name__ == "__main__":
    inner = B1File([Block.bits("100110101001101011010101")])
    outer = B1File([make_layer(inner), Block.text("Hello B1")])
    outer.write("example.b1", crc=True)
    print(B1File.read("example.b1").describe())
