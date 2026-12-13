import json, math, time, argparse, ast, html, pathlib, re, sys, tokenize, io, webbrowser

from radon_std import *
from radon_extra import *
import importlib.abc, importlib.util

class RadonLoader(importlib.abc.SourceLoader):
    def __init__(self,path): self.path=str(path)
    def get_filename(self,fullname): return self.path
    def get_data(self,path): return pathlib.Path(path).read_bytes()
    def source_to_code(self,data,path,**kwargs): return compile(translate(data.decode("utf-8-sig")),path,"exec")
    def exec_module(self,module):
        module.__dict__.update(environment()); super().exec_module(module)
class RadonFinder(importlib.abc.MetaPathFinder):
    def find_spec(self,fullname,path=None,target=None):
        for folder in (sys.path if path is None else path):
            p=pathlib.Path(folder)/ (fullname.rsplit(".",1)[-1]+".rad")
            if p.is_file(): return importlib.util.spec_from_file_location(fullname,p,loader=RadonLoader(p))

def translate(source):
    out=[]
    for line in source.splitlines():
        indent=line[:len(line)-len(line.lstrip())]; s=line.strip()
        s=re.sub(r'^(let|const)\s+', '', s)
        s=re.sub(r'^(async )?function\s+', lambda m:(m[1] or '')+'def ', s)
        s=re.sub(r'^else if\b', 'elif', s)
        m=re.fullmatch(r'repeat\s+(.+):',s)
        if m: s=f'for _radon_index in range({m[1]}):'
        if s.startswith('//'): s='#'+s[2:]
        pattern = r"(?:\"(?:\\.|[^\"\\])*\"|'(?:\\.|[^'\\])*'|#.*|\b(?:true|false|null)\b)"
        s=re.sub(pattern,lambda m: {'true':'True','false':'False','null':'None'}.get(m[0],m[0]),s)
        out.append(indent+s)
    return '\n'.join(out)+'\n'


def ease(t, name="QuintOut"):
    t=max(0,min(1,t)); n=name.lower(); direction='inout' if n.endswith('inout') else 'in' if n.endswith('in') else 'out'; base=re.sub(r'(inout|out|in)$','',n)
    def f(x):
        if base in ('quad','cubic','quart','quint'): return x**{'quad':2,'cubic':3,'quart':4,'quint':5}[base]
        if base=='sine': return 1-math.cos(x*math.pi/2)
        if base=='expo': return 0 if x==0 else 2**(10*x-10)
        if base=='back': return 2.70158*x**3-1.70158*x*x
        if base=='elastic': return x if x in (0,1) else -2**(10*x-10)*math.sin((10*x-10.75)*2*math.pi/3)
        if base=='bounce':
            y=1-x; a=7.5625; d=2.75
            if y<1/d: z=a*y*y
            elif y<2/d: z=a*(y-1.5/d)**2+.75
            elif y<2.5/d: z=a*(y-2.25/d)**2+.9375
            else: z=a*(y-2.625/d)**2+.984375
            return 1-z
        return x
    return f(t) if direction=='in' else 1-f(1-t) if direction=='out' else f(t*2)/2 if t<.5 else 1-f(2-2*t)/2

class Tween:
    def __init__(self, app, start, end, update, duration=1, easing='QuintOut', delay=0, repeat=0, reverse=False):
        self.app=app; self.cancelled=False; self.job=None; self.started=time.perf_counter()+delay; self.duration=max(.001,duration)
        def tick():
            if self.cancelled: return
            elapsed=max(0,time.perf_counter()-self.started); cycle=min(repeat,int(elapsed/self.duration)); t=min(1,elapsed/self.duration-cycle)
            if reverse and cycle%2: t=1-t
            update(start+(end-start)*ease(t,easing))
            if elapsed<self.duration*(repeat+1): self.job=app.root.after(8,tick)
        self.job=app.root.after(max(0,int(delay*1000)),tick)
    def cancel(self):
        self.cancelled=True
        if self.job is not None: self.app.root.after_cancel(self.job)

class Page:
    def __init__(self,title='Radon'):
        self.title=title; self.items=[]; self.css=''; self.js=''; self.tweens=[]
    def element(self,tag,text='',**attrs):
        if not re.fullmatch(r'[a-zA-Z][a-zA-Z0-9-]*',tag): raise ValueError('Invalid tag')
        a=''.join(f' {k.rstrip("_").replace("_","-")}="{html.escape(str(v),quote=True)}"' for k,v in attrs.items())
        self.items.append(f'<{tag}{a}>'+ ('' if tag in {'input','img','br','hr','meta','link'} else html.escape(str(text))+f'</{tag}>'))
        return self
    def heading(self,text): return self.element('h1',text)
    def text(self,text): return self.element('p',text)
    def button(self,text,action=''): return self.element('button',text,onclick=action)
    def input(self,placeholder='',**attrs): return self.element('input',placeholder=placeholder,**attrs)
    def style(self,css): self.css+=css; return self
    def script(self,js): self.js+=js; return self
    def tween(self,selector,duration=1,easing='QuintOut',from_values=None,to_values=None,trigger='load',delay=0,stagger=0,repeat=0,reverse=False):
        if trigger not in ('load','hover','click','scroll'): raise ValueError('Unknown tween trigger')
        if duration<=0 or repeat<0 or delay<0 or stagger<0: raise ValueError('Invalid tween timing')
        self.tweens.append(dict(selector=selector,duration=duration,easing=easing,from_values=from_values or {},to_values=to_values or {},trigger=trigger,delay=delay,stagger=stagger,repeat=repeat,reverse=reverse)); return self
    def save(self,path='index.html'):
        p=pathlib.Path(path); p.write_text('<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>'+html.escape(self.title)+'</title><style>'+self.css+'</style></head><body>'+''.join(self.items)+'<script>'+self.js+'\n'+"(()=>{const configs=CONFIG; const ease=(t,n)=>{n=n.toLowerCase();let d=n.endsWith('inout')?'inout':n.endsWith('in')?'in':'out',b=n.replace(/(inout|out|in)$/,'');function f(x){if(b==='sine')return 1-Math.cos(x*Math.PI/2);if(b==='expo')return x===0?0:2**(10*x-10);if(b==='back')return 2.70158*x**3-1.70158*x*x;if(b==='elastic')return x===0||x===1?x:-(2**(10*x-10))*Math.sin((10*x-10.75)*2*Math.PI/3);if(b==='bounce'){let y=1-x,a=7.5625,d=2.75;return 1-(y<1/d?a*y*y:y<2/d?a*(y-1.5/d)**2+.75:y<2.5/d?a*(y-2.25/d)**2+.9375:a*(y-2.625/d)**2+.984375)}return x**({quad:2,cubic:3,quart:4,quint:5}[b]||1)}return d==='in'?f(t):d==='out'?1-f(1-t):t<.5?f(t*2)/2:1-f(2-2*t)/2};function frame(v){let o={};for(let [k,x] of Object.entries(v)){if(!['x','y','scale','rotation'].includes(k))o[k]=x}if(['x','y','scale','rotation'].some(k=>k in v))o.transform=`translate(${v.x||0}px,${v.y||0}px) rotate(${v.rotation||0}deg) scale(${v.scale??1})`;return o}for(const c of configs){document.querySelectorAll(c.selector).forEach((el,i)=>{let anim;const a=frame(c.from_values),b=frame(c.to_values);function play(back=false){let start=anim?Object.fromEntries(Object.keys(a).map(k=>[k,getComputedStyle(el)[k]])):back?b:a;if(anim)anim.cancel();let end=back?a:b;let frames=Array.from({length:61},(_,j)=>({offset:j/60,easing:'linear'}));/* sampled easing via per-segment offsets is unsuitable for overshoot; interpolate using CSS linear easing */let curve='linear('+Array.from({length:101},(_,j)=>ease(j/100,c.easing).toFixed(5)).join(',')+')';if(!CSS.supports('animation-timing-function',curve))curve='ease-out';let reduced=matchMedia('(prefers-reduced-motion: reduce)').matches;anim=el.animate([start,end],{duration:reduced?1:c.duration*1000,delay:reduced?0:(c.delay+i*c.stagger)*1000,easing:curve,fill:'both',iterations:c.repeat+1,direction:c.reverse?'alternate':'normal'});}if(c.trigger==='hover'){el.addEventListener('pointerenter',()=>play());el.addEventListener('pointerleave',()=>play(true));}else if(c.trigger==='click'){el.addEventListener('click',()=>play());}else if(c.trigger==='scroll'){Object.assign(el.style,a);let ob=new IntersectionObserver(es=>{if(es.some(e=>e.isIntersecting)){play();ob.disconnect()}},{threshold:.15});ob.observe(el)}else play();});}})();".replace('CONFIG',json.dumps(self.tweens).replace('<','\\u003c'))+'</script></body></html>',encoding='utf-8'); return p.resolve()
    def open(self,path='index.html'): webbrowser.open(self.save(path).as_uri())

class App:
    def __init__(self,title='Radon',width=640,height=480):
        import tkinter as tk
        from tkinter import ttk
        self.tk=tk; self.ttk=ttk; self.root=tk.Tk(); self.root.title(title); self.root.geometry(f'{width}x{height}'); self.frame=ttk.Frame(self.root,padding=20); self.frame.pack(fill='both',expand=True)
    def label(self,text='',size=14):
        w=self.ttk.Label(self.frame,text=text,font=('Segoe UI',size)); w.pack(pady=6); return w
    def button(self,text,action):
        w=self.ttk.Button(self.frame,text=text,command=action); w.pack(pady=6); return w
    def input(self,value=''):
        w=self.ttk.Entry(self.frame); w.insert(0,value); w.pack(fill='x',pady=6); return w
    def checkbox(self,text):
        v=self.tk.BooleanVar(); self.ttk.Checkbutton(self.frame,text=text,variable=v).pack(pady=6); return v
    def tween(self,start,end,update,**options): return Tween(self,start,end,update,**options)
    def slider(self,minimum=0,maximum=100,action=None):
        w=self.ttk.Scale(self.frame,from_=minimum,to=maximum,command=action); w.pack(fill='x'); return w
    def dropdown(self,values):
        w=self.ttk.Combobox(self.frame,values=values,state='readonly'); w.pack(fill='x'); return w
    def textbox(self):
        w=self.tk.Text(self.frame,height=5); w.pack(fill='both',expand=True); return w
    def progress(self,maximum=100):
        w=self.ttk.Progressbar(self.frame,maximum=maximum); w.pack(fill='x'); return w
    def show(self): self.root.mainloop()
    def alert(self,message):
        from tkinter import messagebox
        messagebox.showinfo('Radon',message,parent=self.root)
    def after(self,ms,action): return self.root.after(ms,action)

def read(path): return pathlib.Path(path).read_text(encoding='utf-8')
def write(path,text): pathlib.Path(path).write_text(str(text),encoding='utf-8')
def environment():
    from radon_std import __all__
    from radon_extra import __all__ as extra
    return {k:globals()[k] for k in ['App','Page','Tween','ease','read','write']+__all__+extra}

def main():
    if sys.argv[1:2] == ['debug-adapter']:
        import runpy
        sys.argv = ['debugpy.adapter'] + sys.argv[2:]
        runpy.run_module('debugpy.adapter', run_name='__main__'); return
    p=argparse.ArgumentParser(prog='radon'); p.add_argument('--version',action='version',version='Radon 1.0.0'); p.add_argument('command',choices=['run','check','build','diagnostics','install','new']); p.add_argument('file'); p.add_argument('-o','--output'); a=p.parse_args(); path=pathlib.Path(a.file).resolve()
    if a.command=='install':
        import subprocess
        sys.exit(subprocess.call([sys.executable,'-m','pip','install',a.file]))
    if a.command=='new':
        path.mkdir(parents=True,exist_ok=True)
        with (path/'main.rad').open('x',encoding='utf-8') as f: f.write('print("Hello, Radon!")\n')
        return
    if a.command=='diagnostics':
        try: compile(translate(read(path)),str(path),'exec'); print('[]')
        except SyntaxError as e: print(json.dumps([dict(line=e.lineno or 1,column=e.offset or 1,message=e.msg)]))
        return
    try:
        source=translate(read(path)); code=compile(source,str(path),'exec')
        if a.command=='check': print('Syntax OK'); return
        if a.command=='build':
            target=pathlib.Path(a.output or path.with_suffix('.py')); runtime=pathlib.Path(__file__).read_text(encoding='utf-8').split('def main():')[0]; target.write_text(runtime+'\nimport sys\nsys.meta_path.append(RadonFinder())\nglobals().update(environment())\n'+source,encoding='utf-8'); import shutil; lib=target.parent/'radon_std.py'; original=pathlib.Path(__file__).with_name('radon_std.py'); shutil.copyfile(original,lib) if original.resolve()!=lib.resolve() else None; shutil.copyfile(pathlib.Path(__file__).with_name("radon_extra.py"),target.parent/"radon_extra.py") if pathlib.Path(__file__).with_name("radon_extra.py").resolve()!=(target.parent/"radon_extra.py").resolve() else None; print(target); return
        sys.path.insert(0,str(path.parent)); sys.meta_path.append(RadonFinder()); exec(code,dict(environment(),__name__='__main__',__file__=str(path)))
    except Exception as e:
        import traceback
        traceback.print_exc(); sys.exit(1)
if __name__=='__main__': main()
