"""Additional Radon APIs."""
import pathlib, shutil, os, re, uuid, base64, gzip, zipfile, random, datetime, asyncio, subprocess, sys, time, hmac, hashlib, secrets
from collections import deque
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
class Files:
    exists=staticmethod(lambda p:pathlib.Path(p).exists())
    list=staticmethod(lambda p='.':sorted(str(x) for x in pathlib.Path(p).iterdir()))
    mkdir=staticmethod(lambda p:pathlib.Path(p).mkdir(parents=True,exist_ok=True))
    copy=staticmethod(shutil.copy2)
    move=staticmethod(shutil.move)
    remove=staticmethod(lambda p:pathlib.Path(p).unlink())
    read_bytes=staticmethod(lambda p:pathlib.Path(p).read_bytes())
    write_bytes=staticmethod(lambda p,b:pathlib.Path(p).write_bytes(b))
    glob=staticmethod(lambda pattern,p='.':list(pathlib.Path(p).glob(pattern)))
class Events:
    def __init__(self): self.handlers={}
    def on(self,event,fn): self.handlers.setdefault(event,[]).append(fn); return fn
    def off(self,event,fn): self.handlers.get(event,[]).remove(fn)
    def emit(self,event,*args,**kwargs): return [fn(*args,**kwargs) for fn in list(self.handlers.get(event,[]))]
class Timer:
    def __init__(self): self.start=time.perf_counter()
    def elapsed(self): return time.perf_counter()-self.start
    def reset(self): self.start=time.perf_counter()
def clamp(value,minimum,maximum): return max(minimum,min(maximum,value))
def lerp(a,b,t): return a+(b-a)*t
def sleep(seconds): time.sleep(seconds)
def uid(): return str(uuid.uuid4())
def encode64(value): return base64.b64encode(value.encode() if isinstance(value,str) else value).decode()
def decode64(value): return base64.b64decode(value,validate=True)
def compress(value): return gzip.compress(value.encode() if isinstance(value,str) else value)
def decompress(value): return gzip.decompress(value)
def env(name,default=None): return os.getenv(name,default)
def run_process(args,timeout=30): return subprocess.run(args,capture_output=True,text=True,timeout=timeout,shell=False)
def password_hash(password):
    salt=secrets.token_bytes(16); return salt.hex()+':'+hashlib.scrypt(password.encode(),salt=salt,n=16384,r=8,p=1).hex()
def password_verify(password,encoded):
    salt,digest=encoded.split(':'); return hmac.compare_digest(hashlib.scrypt(password.encode(),salt=bytes.fromhex(salt),n=16384,r=8,p=1).hex(),digest)
__all__=['Files','Events','Timer','clamp','lerp','sleep','uid','encode64','decode64','compress','decompress','env','run_process','password_hash','password_verify']
