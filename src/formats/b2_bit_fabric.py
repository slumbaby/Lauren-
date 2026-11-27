"""B2 Bit Fabric — experimental reference implementation.

Declarative only: TRANSFORM blocks describe operations; they never execute
arbitrary machine code.
"""
from dataclasses import dataclass, field
from pathlib import Path
import hashlib, struct

MAGIC = b"B2"
VERSION = 1

RAW_BITS=1; TEXT=2; UINT=3; CONTAINER=4; TRANSFORM=5
REFERENCE=6; METADATA=7; CHECKSUM=8; SIGNATURE=9; INDEX=10
PATCH=11; STREAM=12; SCHEMA=13; B1_COMPAT=14; B2_CONTAINER=15

def pack_bits(bits):
    if any(c not in "01" for c in bits):
        raise ValueError("bits must contain only 0 or 1")
    out=bytearray((len(bits)+7)//8)
    for i,c in enumerate(bits):
        if c=="1": out[i//8] |= 1 << (7-i%8)
    return bytes(out)

def unpack_bits(data,n):
    return "".join(str((data[i//8]>>(7-i%8))&1) for i in range(n))

@dataclass
class Block:
    id: int
    parent: int
    type: int
    flags: int
    bit_count: int
    payload: bytes

    def encode(self):
        if len(self.payload)!=(self.bit_count+7)//8:
            raise ValueError("payload length != bit count")
        return struct.pack(">QQHHQ",self.id,self.parent,self.type,
                           self.flags,self.bit_count)+self.payload

    @staticmethod
    def content_id(type,flags,bit_count,payload):
        h=hashlib.sha256(
            struct.pack(">HHQ",type,flags,bit_count)+payload
        ).digest()
        return int.from_bytes(h[:8],"big")

    @classmethod
    def bits(cls,bits,parent=0,flags=0,type=RAW_BITS):
        p=pack_bits(bits)
        return cls(cls.content_id(type,flags,len(bits),p),parent,type,
                   flags,len(bits),p)

    @classmethod
    def text(cls,text,parent=0):
        p=text.encode("utf-8")
        return cls(cls.content_id(TEXT,0,len(p)*8,p),parent,TEXT,0,len(p)*8,p)

    def bits_value(self):
        return unpack_bits(self.payload,self.bit_count)

@dataclass
class B2File:
    blocks:list[Block]=field(default_factory=list)
    root_id:int=0
    flags:int=0

    def add(self,b):
        self.blocks.append(b)
        if not self.root_id: self.root_id=b.id
        return b.id

    def encode(self):
        header=struct.pack(">2sBBIQ",MAGIC,VERSION,self.flags,
                           len(self.blocks),self.root_id)
        return header+b"".join(b.encode() for b in self.blocks)

    def write(self,path):
        Path(path).write_bytes(self.encode())

    @classmethod
    def decode(cls,data):
        if len(data)<24: raise ValueError("truncated B2 header")
        magic,ver,flags,count,root=struct.unpack_from(">2sBBIQ",data,0)
        if magic!=MAGIC or ver!=VERSION: raise ValueError("unsupported B2")
        off=16
        blocks=[]
        for _ in range(count):
            if off+28>len(data): raise ValueError("truncated block header")
            bid,parent,t,fl,n=struct.unpack_from(">QQHHQ",data,off)
            off+=28
            size=(n+7)//8
            if off+size>len(data): raise ValueError("truncated payload")
            blocks.append(Block(bid,parent,t,fl,n,data[off:off+size]))
            off+=size
        if off!=len(data): raise ValueError("trailing bytes")
        return cls(blocks,root,flags)

    @classmethod
    def read(cls,path):
        return cls.decode(Path(path).read_bytes())

    def verify_ids(self):
        for b in self.blocks:
            expected=Block.content_id(b.type,b.flags,b.bit_count,b.payload)
            if b.id!=expected:
                raise ValueError(f"content ID mismatch: {b.id:016X}")
        return True

    def children(self,parent_id):
        return [b for b in self.blocks if b.parent==parent_id]

    def describe(self):
        lines=[f"B2 v{VERSION} | blocks={len(self.blocks)} | root={self.root_id:016X}"]
        for b in self.blocks:
            lines.append(f"{b.id:016X} parent={b.parent:016X} "
                         f"type=0x{b.type:04X} bits={b.bit_count}")
        return "\n".join(lines)

if __name__=="__main__":
    f=B2File()
    root=f.add(Block.bits("100110101001101011010101"))
    text=f.add(Block.text("B2: Bit Fabric",parent=root))
    f.write("example.b2")
    loaded=B2File.read("example.b2")
    loaded.verify_ids()
    print(loaded.describe())
