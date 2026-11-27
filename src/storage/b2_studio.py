"""
B2 Bit Fabric Studio
Local desktop/web interface.

Run:
    python b2_studio.py
Then open the printed local address in a browser.

Uses only Python standard library + SQLite.
"""

import argparse, hashlib, html, http.server, json, mimetypes, os, sqlite3, struct, tempfile, threading, urllib.parse
from pathlib import Path

MAGIC=b"B2"; VERSION=1; UPLOAD=0x0100
HOST="127.0.0.1"
MAX_UPLOAD_BYTES=32*1024*1024

def cid(t,f,n,p):
    return hashlib.sha256(struct.pack(">HHQ",t,f,n)+p).digest()[:8]

def parse_b2(data):
    """Parse and fully validate a B2 v1 container before persistence."""
    if len(data)<16 or data[:2]!=MAGIC:
        raise ValueError("Invalid B2 file")
    ver=data[2]
    if ver!=VERSION:
        raise ValueError(f"Unsupported B2 version {ver}")
    count=struct.unpack_from(">I",data,4)[0]
    root=struct.unpack_from(">Q",data,8)[0]
    off=16; blocks=[]; ids=set()
    for _ in range(count):
        if off+28>len(data):
            raise ValueError("Truncated block header")
        bid,parent,t,flags,bits=struct.unpack_from(">QQHHQ",data,off)
        off+=28
        if bid in ids:
            raise ValueError("Duplicate block ID")
        size=(bits+7)//8
        if off+size>len(data):
            raise ValueError("Truncated payload")
        payload=data[off:off+size]
        off+=size
        # B2 requires unused low bits of the final byte to be zero.
        if bits % 8 and payload and payload[-1] & ((1 << (8-(bits % 8))) - 1):
            raise ValueError("Non-zero padding bits")
        expected=int.from_bytes(cid(t,flags,bits,payload),"big")
        if bid != expected:
            raise ValueError("Content ID mismatch")
        ids.add(bid)
        blocks.append((bid,parent,t,flags,bits,payload))
    if off!=len(data):
        raise ValueError("Trailing bytes")
    if count == 0:
        if root != 0:
            raise ValueError("Empty B2 must have zero root ID")
    elif root not in ids:
        raise ValueError("Root ID not present")
    for bid,parent,t,flags,bits,payload in blocks:
        if parent != 0 and parent not in ids:
            raise ValueError("Parent ID not present")
    return root,blocks

class Store:
    def __init__(self,path):
        self.path=path
        self.c=sqlite3.connect(path,check_same_thread=False)
        self.c.execute("PRAGMA journal_mode=WAL")
        self.c.executescript("""
        CREATE TABLE IF NOT EXISTS objects(
          id BLOB PRIMARY KEY,type INTEGER,flags INTEGER,bits INTEGER,data BLOB,created INTEGER);
        CREATE TABLE IF NOT EXISTS files(
          id BLOB PRIMARY KEY,name TEXT,size INTEGER,sha256 TEXT,created INTEGER);
        CREATE TABLE IF NOT EXISTS edges(
          parent BLOB,child BLOB,PRIMARY KEY(parent,child));
        """)
        self.c.commit()

    def upload(self,name,data):
        import time
        now=int(time.time())
        i=cid(UPLOAD,0,len(data)*8,data)
        with self.c:
            self.c.execute("INSERT OR IGNORE INTO objects VALUES(?,?,?,?,?,?)",
                           (i,UPLOAD,0,len(data)*8,data,now))
            self.c.execute("INSERT OR REPLACE INTO files VALUES(?,?,?,?,?)",
                           (i,name,len(data),hashlib.sha256(data).hexdigest(),now))
        return i.hex()

    def import_b2(self,name,data):
        import time
        root,blocks=parse_b2(data); now=int(time.time())
        with self.c:
            for i,parent,t,f,bits,payload in blocks:
                ib=i.to_bytes(8,"big")
                self.c.execute("INSERT OR IGNORE INTO objects VALUES(?,?,?,?,?,?)",
                               (ib,t,f,bits,payload,now))
                if parent != 0:
                    self.c.execute("INSERT OR IGNORE INTO edges VALUES(?,?)",
                                   (parent.to_bytes(8,"big"),ib))
            root_bytes=root.to_bytes(8,"big")
            self.c.execute("INSERT OR REPLACE INTO files VALUES(?,?,?,?,?)",
                           (root_bytes,name,len(data),hashlib.sha256(data).hexdigest(),now))
        return root_bytes.hex()

    def files(self):
        return self.c.execute(
          "SELECT id,name,size,sha256,created FROM files ORDER BY created DESC").fetchall()

    def object(self,hexid):
        return self.c.execute(
          "SELECT id,type,flags,bits,data FROM objects WHERE id=?",
          (bytes.fromhex(hexid),)).fetchone()

    def stats(self):
        return (
          self.c.execute("SELECT COUNT(*) FROM objects").fetchone()[0],
          self.c.execute("SELECT COUNT(*) FROM files").fetchone()[0],
          self.c.execute("SELECT COALESCE(SUM(LENGTH(data)),0) FROM objects").fetchone()[0]
        )

    def close(self):
        self.c.close()

PAGE = """<!doctype html>
<html>
<head>
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>B2 Bit Fabric Studio</title>
<style>
body{margin:0;background:#0b1020;color:#e9eefb;font:15px system-ui, sans-serif}
header{padding:22px 28px;border-bottom:1px solid #26304a;background:#11182b}
h1{margin:0 0 5px;font-size:25px} .muted{color:#91a0bd}
main{max-width:1100px;margin:25px auto;padding:0 18px}
.grid{display:grid;grid-template-columns:repeat(3,1fr);gap:14px}
.card{background:#121a2e;border:1px solid #273351;border-radius:12px;padding:18px}
.big{font-size:27px;font-weight:700}
.drop{border:2px dashed #46577e;border-radius:15px;padding:38px;text-align:center;margin:18px 0}
.drop.drag{border-color:#91b5ff;background:#18223b}
button{background:#315fbf;color:white;border:0;border-radius:8px;padding:10px 15px;cursor:pointer}
input{background:#0c1324;color:white;border:1px solid #33415f;padding:10px;border-radius:8px}
table{width:100%;border-collapse:collapse}.row{border-bottom:1px solid #273351}
td,th{text-align:left;padding:12px 8px}.mono{font-family:ui-monospace,monospace;font-size:12px;word-break:break-all}
a{color:#9fc0ff;text-decoration:none}
.error{color:#ff9b9b}.ok{color:#9dffbd}
@media(max-width:700px){.grid{grid-template-columns:1fr}}
</style></head>
<body>
<header><h1>◈ B2 Bit Fabric Studio</h1><div class="muted">Bit-native storage, layers, objects &amp; database</div></header>
<main>
<section class="grid">
<div class="card"><div class="muted">Objects</div><div id="objects" class="big">—</div></div>
<div class="card"><div class="muted">Files</div><div id="files" class="big">—</div></div>
<div class="card"><div class="muted">Stored bytes</div><div id="bytes" class="big">—</div></div>
</section>

<div id="drop" class="drop">
  <b>Drop files here</b><br>
  <span class="muted">or choose files to store in the B2 database</span><br><br>
  <input id="picker" type="file" multiple>
  <p><button onclick="document.getElementById('b2picker').click()">Import B2 file</button>
  <input id="b2picker" type="file" accept=".b2" hidden></p>
</div>
<div id="status"></div>

<div class="card">
<h2>Storage</h2>
<table><thead><tr><th>Name</th><th>Size</th><th>SHA-256</th><th>Object</th></tr></thead>
<tbody id="list"></tbody></table>
</div>
</main>
<script>
const drop=document.getElementById('drop'), picker=document.getElementById('picker');
drop.ondragover=e=>{e.preventDefault();drop.classList.add('drag')};
drop.ondragleave=()=>drop.classList.remove('drag');
drop.ondrop=e=>{e.preventDefault();drop.classList.remove('drag');upload([...e.dataTransfer.files])};
picker.onchange=e=>upload([...e.target.files]);
document.getElementById('b2picker').onchange=e=>importB2(e.target.files[0]);

async function upload(files){
 for(const f of files){
  const fd=new FormData(); fd.append('file',f);
  statusMsg('Uploading '+f.name+'…');
  const r=await fetch('/api/upload',{method:'POST',body:fd});
  const j=await r.json(); statusMsg(j.error||('Stored '+f.name),!j.error);
 }
 refresh();
}
async function importB2(f){
 if(!f)return;
 const fd=new FormData();fd.append('file',f);
 statusMsg('Importing '+f.name+'…');
 const r=await fetch('/api/import-b2',{method:'POST',body:fd});
 const j=await r.json();statusMsg(j.error||('Imported '+f.name),!j.error);refresh();
}
function statusMsg(s,ok=false){const p=document.createElement('p');p.className=ok?'ok':'error';p.textContent=s;const box=document.getElementById('status');box.replaceChildren(p)}
function size(n){return n<1024?n+' B':n<1048576?(n/1024).toFixed(1)+' KB':(n/1048576).toFixed(1)+' MB'}
async function refresh(){
 const r=await fetch('/api/state');const j=await r.json();
 objects.textContent=j.stats[0];files.textContent=j.stats[1];bytes.textContent=size(j.stats[2]);
 list.replaceChildren(...j.files.map(x=>{const tr=document.createElement('tr');tr.className='row';const td1=document.createElement('td');td1.textContent=x.name;const td2=document.createElement('td');td2.textContent=size(x.size);const td3=document.createElement('td');td3.className='mono';td3.textContent=x.sha256;const td4=document.createElement('td');const a=document.createElement('a');a.href='/api/object/'+encodeURIComponent(x.id);a.textContent=x.id.slice(0,16)+'…';td4.append(a);tr.append(td1,td2,td3,td4);return tr;}));
}
function esc(s){return s.replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]))}
refresh();
</script>
</body></html>"""

class Handler(http.server.BaseHTTPRequestHandler):
    store=None
    def send(self,code,body,ctype="text/html"):
        b=body.encode() if isinstance(body,str) else body
        self.send_response(code);self.send_header("Content-Type",ctype+"; charset=utf-8")
        self.send_header("Content-Length",str(len(b)))
        self.send_header("X-Content-Type-Options","nosniff")
        self.send_header("X-Frame-Options","DENY")
        self.send_header("Content-Security-Policy","default-src 'self'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; connect-src 'self'; img-src 'self' data:")
        self.send_header("Referrer-Policy","no-referrer")
        self.end_headers();self.wfile.write(b)
    def do_GET(self):
        u=urllib.parse.urlparse(self.path)
        if u.path=="/": return self.send(200,PAGE)
        if u.path=="/api/state":
            st=self.store.stats()
            fs=[{"id":r[0].hex(),"name":r[1],"size":r[2],"sha256":r[3],"created":r[4]} for r in self.store.files()]
            return self.send(200,json.dumps({"stats":st,"files":fs}),"application/json")
        if u.path.startswith("/api/object/"):
            oid=u.path.rsplit("/",1)[-1]
            try:
                r=self.store.object(oid)
                if not r:return self.send(404,b"not found","text/plain")
                headers={"id":r[0].hex(),"type":r[1],"flags":r[2],"bits":r[3],"bytes":len(r[4])}
                return self.send(200,json.dumps(headers,indent=2),"application/json")
            except Exception as e:return self.send(400,str(e),"text/plain")
        return self.send(404,b"not found","text/plain")
    def do_POST(self):
        u=urllib.parse.urlparse(self.path)
        try:
            length=int(self.headers.get("Content-Length","-1"))
        except ValueError:
            return self.send(400,b"invalid content length","text/plain")
        if length < 0 or length > MAX_UPLOAD_BYTES + 1024*1024:
            return self.send(413,b"request too large","text/plain")
        body=self.rfile.read(length)
        if len(body) != length:
            return self.send(400,b"incomplete request","text/plain")
        # Bounded multipart parser for the local UI.
        ct=self.headers.get("Content-Type","")
        if not ct.lower().startswith("multipart/form-data;") or "boundary=" not in ct.lower():
            return self.send(400,b"multipart required","text/plain")
        boundary=ct.split("boundary=",1)[1].strip().strip('"').encode("ascii","strict")
        if not boundary or len(boundary)>200:
            return self.send(400,b"invalid boundary","text/plain")
        parts=body.split(b"--"+boundary)
        found=None
        for part in parts:
            if b"\r\n\r\n" not in part:continue
            head,data=part.split(b"\r\n\r\n",1)
            if b'filename="' in head:
                name=head.split(b'filename="',1)[1].split(b'"',1)[0].decode("utf-8","replace")
                if data.endswith(b"\r\n"):data=data[:-2]
                found=(name,data);break
        if not found:return self.send(400,b"file missing","text/plain")
        name,data=found
        if len(data) > MAX_UPLOAD_BYTES:
            return self.send(413,b"file too large","text/plain")
        try:
            if u.path=="/api/upload":
                oid=self.store.upload(name,data)
            elif u.path=="/api/import-b2":
                oid=self.store.import_b2(name,data)
            else:return self.send(404,b"not found","text/plain")
            return self.send(200,json.dumps({"ok":True,"id":oid}),"application/json")
        except Exception as e:return self.send(400,json.dumps({"error":str(e)}),"application/json")

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--port",type=int,default=8787)
    ap.add_argument("--db",default="b2_storage.sqlite")
    ap.add_argument("--host",default=HOST)
    a=ap.parse_args()
    store=Store(a.db);Handler.store=store
    server=http.server.ThreadingHTTPServer((a.host,a.port),Handler)
    print(f"B2 Bit Fabric Studio: http://{a.host}:{a.port}")
    print(f"Database: {Path(a.db).resolve()}")
    try:server.serve_forever()
    except KeyboardInterrupt:pass
    finally:server.server_close();store.close()

if __name__=="__main__":main()
