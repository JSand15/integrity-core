import json,os,re,tempfile,time
from datetime import datetime,timezone
from pathlib import Path
from .patterns import tags_for
_SECRET=re.compile(r"(?i)(\\b(?:key|token|secret|password|passwd|pass|authorization)\\b\\s*[=:]\\s*)[^\\s,;]+")
def redact(command,limit=500):
    if command is None:return None
    s=str(command); s=_SECRET.sub(r"\\1[REDACTED]",s); s=re.sub(r"(?i)(?:sk-|ghp-|gho-|xox[baprs]-|AKIA)[A-Za-z0-9_./+=:-]+","[REDACTED]",s); s=re.sub(r"(https?://)[^/@:\s]+:[^/@\s]+@","\\1[REDACTED]@",s); return s[:limit]
def session_ledger(inp,name="integrity"):
    root=os.environ.get("CLAUDE_PLUGIN_DATA") or tempfile.gettempdir(); p=Path(root)/name/"sessions"; p.mkdir(parents=True,exist_ok=True); sid=re.sub(r"[^A-Za-z0-9_.-]","_",str(inp.get("session_id") or "unknown")); return p/(sid+".jsonl")
def project_ledger(cwd,name="integrity"):
    p=Path(cwd)/("."+name); p.mkdir(parents=True,exist_ok=True); g=p/".gitignore"; g.exists() or g.write_text("*\n"); return p/"ledger.jsonl"
def event_from_hook(inp):
    ti=inp.get("tool_input") or {}; cmd=ti.get("command") if isinstance(ti,dict) else None; files=[]
    for k in ("file_path","path","paths","files"):
        v=ti.get(k) if isinstance(ti,dict) else None
        if isinstance(v,str): files.append(v)
        elif isinstance(v,list): files.extend(map(str,v))
    err=inp.get("error"); return {"v":1,"ts":datetime.now(timezone.utc).isoformat().replace("+00:00","Z"),"session":str(inp.get("session_id") or ""),"tool":str(inp.get("tool_name") or ""),"kind":"command" if cmd is not None else "edit","command":redact(cmd),"files":files[:100],"ok":not bool(err),"exit_code":None,"tags":tags_for(cmd or ""),"extra":{"error":str(err)[:500]} if err else {}}
def append(path,event):
    p=Path(path); p.parent.mkdir(parents=True,exist_ok=True); data=(json.dumps(event,separators=(",",":"))+"\n").encode(); fd=os.open(str(p),os.O_WRONLY|os.O_CREAT|os.O_APPEND,0o600)
    try: os.write(fd,data)
    finally: os.close(fd)
def read(path,max_bytes=1048576):
    p=Path(path)
    if not p.exists(): return []
    with p.open("rb") as f: f.seek(0,2); size=f.tell(); f.seek(max(0,size-max_bytes)); raw=f.read()
    if size>max_bytes: raw=raw.split(b"\n",1)[-1]
    out=[]
    for line in raw.splitlines():
        try:
            x=json.loads(line)
            if isinstance(x,dict) and x.get("v",0)<=1: out.append(x)
        except Exception: pass
    return out
def last(path,kind=None,tag=None):
    for x in reversed(read(path)):
        if kind and x.get("kind")!=kind: continue
        if tag and tag not in x.get("tags",[]): continue
        return x
    return None
def prune(dir_,days=14):
    cutoff=time.time()-days*86400; n=0
    for f in Path(dir_).glob("*.jsonl") if Path(dir_).exists() else []:
        try:
            if f.stat().st_mtime<cutoff:f.unlink();n+=1
        except OSError:pass
    return n
