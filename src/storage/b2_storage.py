#!/usr/bin/env python3
import argparse, hashlib, sqlite3, struct, time
from pathlib import Path
MAGIC=b"B2"; VERSION=1
UPLOAD=0x0100

def cid(t,f,n,p):
    return hashlib.sha256(struct.pack(">HHQ",t,f,n)+p).digest()[:8]
def new_b2():
    return bytearray(struct.pack(">2sBBIQ",MAGIC,VERSION,0,0,0))
def add_block(b,t,p,parent=0,flags=0,bits=None):
    """Append one B2 block. IDs and parent IDs are encoded as uint64 values."""
    bits=len(p)*8 if bits is None else bits
    parent_id = int.from_bytes(parent, "big") if isinstance(parent, (bytes, bytearray)) else int(parent)
    id_value = int.from_bytes(cid(t,flags,bits,p), "big")
    raw=struct.pack(">QQHHQ",id_value,parent_id,t,flags,bits)+p
    c=struct.unpack_from(">I",b,4)[0]
    if c==0: struct.pack_into(">Q",b,8,id_value)
    struct.pack_into(">I",b,4,c+1); b.extend(raw); return id_value
def parse(data):
    if len(data)<16 or data[:2]!=MAGIC: raise ValueError("invalid B2")
    n=struct.unpack_from(">I",data,4)[0]; root=struct.unpack_from(">Q",data,8)[0]; o=16; out=[]
    for _ in range(n):
        if o+28>len(data): raise ValueError("truncated header")
        i,par,t,f,bits=struct.unpack_from(">QQHHQ",data,o); o+=28
        sz=(bits+7)//8
        if o+sz>len(data): raise ValueError("truncated payload")
        out.append((i,par,t,f,bits,data[o:o+sz])); o+=sz
    if o!=len(data): raise ValueError("trailing data")
    return root,out
class DB:
    def __init__(self,path):
        self.c=sqlite3.connect(path); self.c.execute("PRAGMA journal_mode=WAL")
        self.c.executescript("""CREATE TABLE IF NOT EXISTS objects(id BLOB PRIMARY KEY,type INTEGER,flags INTEGER,bits INTEGER,data BLOB,created INTEGER);
CREATE TABLE IF NOT EXISTS files(id BLOB PRIMARY KEY,name TEXT,size INTEGER,sha256 TEXT,created INTEGER);
CREATE TABLE IF NOT EXISTS edges(parent BLOB,child BLOB,PRIMARY KEY(parent,child));""")
    def upload(self,path):
        p=Path(path); raw=p.read_bytes(); i=cid(UPLOAD,0,len(raw)*8,raw); now=int(time.time())
        with self.c:
            self.c.execute("INSERT OR IGNORE INTO objects VALUES(?,?,?,?,?,?)",(i,UPLOAD,0,len(raw)*8,raw,now))
            self.c.execute("INSERT OR REPLACE INTO files VALUES(?,?,?,?,?)",(i,p.name,len(raw),hashlib.sha256(raw).hexdigest(),now))
        return i.hex()
    def import_b2(self,path):
        raw=Path(path).read_bytes(); root,bs=parse(raw); now=int(time.time())
        root_blob=root.to_bytes(8,"big")
        with self.c:
            for i,par,t,f,n,p in bs:
                id_blob=i.to_bytes(8,"big")
                self.c.execute("INSERT OR IGNORE INTO objects VALUES(?,?,?,?,?,?)",(id_blob,t,f,n,p,now))
                if par != 0:
                    self.c.execute("INSERT OR IGNORE INTO edges VALUES(?,?)",(par.to_bytes(8,"big"),id_blob))
            self.c.execute("INSERT OR REPLACE INTO files VALUES(?,?,?,?,?)",(root_blob,Path(path).name,len(raw),hashlib.sha256(raw).hexdigest(),now))
        return root_blob.hex()
    def list(self):
        return self.c.execute("SELECT id,name,size,sha256 FROM files ORDER BY created DESC").fetchall()
    def export(self,i,out):
        r=self.c.execute("SELECT data FROM objects WHERE id=?",(bytes.fromhex(i),)).fetchone()
        if not r: raise KeyError("object not found")
        Path(out).write_bytes(r[0])
    def close(self): self.c.close()
def main():
    a=argparse.ArgumentParser(description="B2 database storage")
    a.add_argument("--db",default="b2_storage.sqlite"); s=a.add_subparsers(dest="cmd",required=True)
    q=s.add_parser("upload"); q.add_argument("file")
    q=s.add_parser("import-b2"); q.add_argument("file")
    s.add_parser("list")
    q=s.add_parser("export"); q.add_argument("id"); q.add_argument("output")
    q=s.add_parser("make-b2"); q.add_argument("file"); q.add_argument("output")
    q=s.add_parser("inspect"); q.add_argument("file")
    x=a.parse_args(); d=DB(x.db)
    try:
        if x.cmd=="upload": print("stored",d.upload(x.file))
        elif x.cmd=="import-b2": print("root",d.import_b2(x.file))
        elif x.cmd=="list":
            for r in d.list(): print(r[0].hex(),r[1],r[2],r[3])
        elif x.cmd=="export": d.export(x.id,x.output); print("exported",x.output)
        elif x.cmd=="make-b2":
            raw=Path(x.file).read_bytes(); b=new_b2(); add_block(b,UPLOAD,raw); Path(x.output).write_bytes(b); print("created",x.output)
        elif x.cmd=="inspect":
            root,bs=parse(Path(x.file).read_bytes()); print("root",f"{root:016X}","blocks",len(bs))
            for i,par,t,f,n,p in bs: print(f"{i:016X}","parent",f"{par:016X}","type",hex(t),"bits",n)
    finally: d.close()
if __name__=="__main__": main()
