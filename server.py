import os,json,mimetypes
from urllib.parse import unquote,quote
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
BASE=os.path.dirname(os.path.abspath(__file__))
DIRS=["/sdcard/Download","/sdcard/Music","/storage/emulated/0/Download","/storage/emulated/0/Music"]
EXTS=(".mp3",".m4a",".wav",".ogg",".flac",".aac",".opus")
def scan():
 out,seen=[],set()
 for d in DIRS:
  if not os.path.isdir(d): continue
  for r,_,fs in os.walk(d):
   for f in sorted(fs):
    if f.lower().endswith(EXTS):
     p=os.path.realpath(os.path.join(r,f))
     if p in seen: continue
     seen.add(p)
     out.append({"name":os.path.splitext(f)[0],"url":"/stream?path="+quote(p)})
 out.sort(key=lambda x:x["name"].lower()); return out
class H(SimpleHTTPRequestHandler):
 def __init__(self,*a,**kw): super().__init__(*a,directory=BASE,**kw)
 def do_GET(self):
  if self.path.startswith("/api/songs"):
   b=json.dumps(scan(),ensure_ascii=False).encode()
   self.send_response(200); self.send_header("Content-Type","application/json; charset=utf-8"); self.send_header("Content-Length",str(len(b))); self.end_headers(); self.wfile.write(b); return
  if self.path.startswith("/stream?path="):
   raw=unquote(self.path.split("path=",1)[1].split("&",1)[0]); p=os.path.realpath(raw)
   if not os.path.isfile(p): self.send_error(404); return
   sz=os.path.getsize(p); ct=mimetypes.guess_type(p)[0] or "audio/mpeg"; rng=self.headers.get("Range")
   if rng:
    a,b=rng.replace("bytes=","").split("-"); s=int(a) if a else 0; e=min(int(b) if b else sz-1,sz-1)
    self.send_response(206); self.send_header("Content-Type",ct); self.send_header("Accept-Ranges","bytes"); self.send_header("Content-Range",f"bytes {s}-{e}/{sz}"); self.send_header("Content-Length",str(e-s+1)); self.end_headers()
    with open(p,"rb") as f:
     f.seek(s); rem=e-s+1
     while rem>0:
      ch=f.read(min(65536,rem))
      if not ch: break
      self.wfile.write(ch); rem-=len(ch)
   else:
    self.send_response(200); self.send_header("Content-Type",ct); self.send_header("Accept-Ranges","bytes"); self.send_header("Content-Length",str(sz)); self.end_headers()
    with open(p,"rb") as f:
     while True:
      ch=f.read(65536)
      if not ch: break
      self.wfile.write(ch)
   return
  return super().do_GET()
if __name__=="__main__":
 print("Euri X Auto-Scan: http://127.0.0.1:8090")
 ThreadingHTTPServer(("127.0.0.1",8090),H).serve_forever()
