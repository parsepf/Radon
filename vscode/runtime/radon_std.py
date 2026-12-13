"""Radon standard library, using Python's standard library only."""
import json, pathlib, sqlite3, urllib.request, urllib.parse, threading, concurrent.futures, time, os, shutil, csv, hashlib, secrets, datetime, mimetypes, re
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from html import escape

def request(url, method='GET', data=None, headers=None, timeout=15):
    headers=dict(headers or {})
    if isinstance(data,(dict,list)):
        data=json.dumps(data).encode(); headers.setdefault('Content-Type','application/json')
    elif isinstance(data,str): data=data.encode()
    with urllib.request.urlopen(urllib.request.Request(url,data=data,headers=headers,method=method),timeout=timeout) as r:
        return Response(r.read(),r.status,dict(r.headers))
class Response:
    def __init__(self,body,status=200,headers=None):
        self.body=body.encode() if isinstance(body,str) else body; self.status=status; self.headers=headers or {}
    @property
    def text(self): return self.body.decode('utf-8')
    def json(self): return json.loads(self.body)
class Database:
    def __init__(self,path=':memory:'): self.path=path; self.conn=sqlite3.connect(path,check_same_thread=False); self.conn.row_factory=sqlite3.Row; self.lock=threading.RLock()
    def execute(self,sql,params=()):
        with self.lock,self.conn:
            c=self.conn.execute(sql,params); return c.lastrowid
    def query(self,sql,params=()):
        with self.lock: return [dict(r) for r in self.conn.execute(sql,params)]
    def close(self):
        with self.lock: self.conn.close()
class Request:
    def __init__(self,h):
        u=urllib.parse.urlsplit(h.path); self.path=u.path; self.query=urllib.parse.parse_qs(u.query); self.method=h.command; self.headers=h.headers
        n=int(h.headers.get('Content-Length','0'))
        if not 0<=n<=10_000_000: raise ValueError('Invalid body size')
        self.body=h.rfile.read(n)
    def json(self): return json.loads(self.body)
class Server:
    def __init__(self): self.routes={}; self.httpd=None
    def route(self,path,handler=None,method='GET'):
        def register(fn): self.routes[(method.upper(),path)]=fn; return fn
        return register(handler) if handler else register
    def listen(self,port=8000,host='127.0.0.1'):
        owner=self
        class Handler(BaseHTTPRequestHandler):
            def dispatch(self):
                try:
                    req=Request(self); fn=owner.routes.get((req.method,req.path))
                    result=fn(req) if fn else Response('Not found',404)
                    if isinstance(result,(dict,list)): result=Response(json.dumps(result),headers={'Content-Type':'application/json'})
                    if not isinstance(result,Response): result=Response(str(result),headers={'Content-Type':'text/html; charset=utf-8'})
                except Exception: result=Response('Internal server error',500)
                self.send_response(result.status)
                for k,v in result.headers.items(): self.send_header(k,v)
                self.send_header('Content-Length',str(len(result.body))); self.end_headers(); self.wfile.write(result.body)
            do_GET=do_POST=do_PUT=do_DELETE=do_PATCH=dispatch
        self.httpd=ThreadingHTTPServer((host,port),Handler); print(f'Radon server: http://{host}:{self.httpd.server_port}',flush=True)
        try: self.httpd.serve_forever()
        finally: self.httpd.server_close()
    def stop(self):
        if self.httpd: self.httpd.shutdown()
def spawn(fn,*args,**kwargs):
    future=concurrent.futures.Future()
    def run():
        if future.set_running_or_notify_cancel():
            try: future.set_result(fn(*args,**kwargs))
            except BaseException as e: future.set_exception(e)
    threading.Thread(target=run,daemon=True).start(); return future

def read_json(path): return json.loads(pathlib.Path(path).read_text(encoding='utf-8'))
def write_json(path,value): pathlib.Path(path).write_text(json.dumps(value,indent=2),encoding='utf-8')
def read_csv(path):
    with open(path,encoding='utf-8',newline='') as f: return list(csv.DictReader(f))
def write_csv(path,rows):
    rows=list(rows)
    if not rows: raise ValueError('CSV requires at least one row')
    with open(path,'w',encoding='utf-8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
def sha256(value): return hashlib.sha256(value.encode() if isinstance(value,str) else value).hexdigest()
__all__=['request','Response','Database','Server','Request','spawn','read_json','write_json','read_csv','write_csv','sha256']
