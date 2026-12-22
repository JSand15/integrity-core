import json,os,re,tempfile,time
from datetime import datetime,timezone
from pathlib import Path
from .patterns import tags_for
_WORD=r"(?:api[_-]?key|access[_-]?key|private[_-]?key|key|token|secret|password|passwd|pass|authorization)"
_VALUE=r"(?:\"[^\"]*\"|'[^']*'|(?:(?:Bearer|Basic|Token)\s+)?[^\s,;\"']+)"
# NAME=value, NAME: value, "NAME": "value"; NAME may have a prefix or suffix, as in GITHUB_TOKEN
_SECRET=re.compile(r"(?i)((?<![A-Za-z0-9])(?:[A-Za-z0-9]+[_-])*"+_WORD+r"(?:[_-][A-Za-z0-9]+)*[\"']?\s*[=:]\s*)"+_VALUE)
_FLAG=re.compile(r"(?i)(--?(?:[A-Za-z0-9]+-)*"+_WORD+r"\s+)(?!-)"+_VALUE)
_KNOWN=re.compile(r"(?<![A-Za-z0-9])(?:sk-|gh[pousr]_|github_pat_|xox[abeprs]-|AKIA)[A-Za-z0-9_./+=-]{6,}")
_URL=re.compile(r"(?i)(\b[a-z][a-z0-9+.-]*://[^\s/:@]*:)[^\s/@]+(?=@)")
def redact(command,limit=500):
    if command is None:return None
    s=str(command)
    s=_URL.sub(r"\1[REDACTED]",s)
    s=_SECRET.sub(r"\1[REDACTED]",s)
    s=_FLAG.sub(r"\1[REDACTED]",s)
    s=_KNOWN.sub("[REDACTED]",s)
    return s[:limit]
def session_ledger(inp,name="integrity"):
    root=os.environ.get("CLAUDE_PLUGIN_DATA") or tempfile.gettempdir()
    p=Path(root)/name/"sessions";p.mkdir(parents=True,exist_ok=True)
    sid=re.sub(r"[^A-Za-z0-9_.-]","_",str(inp.get("session_id") or "unknown"));return p/(sid+".jsonl")
def project_ledger(cwd,name="integrity"):
    p=Path(cwd)/("."+name);p.mkdir(parents=True,exist_ok=True);g=p/".gitignore"
    if not g.exists():g.write_text("*\n")
    return p/"ledger.jsonl"
def event_from_hook(inp):
    ti=inp.get("tool_input") or {};cmd=ti.get("command") if isinstance(ti,dict) else None;files=[]
    for k in ("file_path","path","paths","files"):
        v=ti.get(k) if isinstance(ti,dict) else None
        if isinstance(v,str):files.append(v)
        elif isinstance(v,list):files.extend(map(str,v))
    err=inp.get("error")
    return {"v":1,"ts":datetime.now(timezone.utc).isoformat().replace("+00:00","Z"),"session":str(inp.get("session_id") or ""),"tool":str(inp.get("tool_name") or ""),"kind":"command" if cmd is not None else "edit","command":redact(cmd),"files":files[:100],"ok":not bool(err),"exit_code":None,"tags":tags_for(cmd or ""),"extra":{"error":redact(err)} if err else {}}
def append(path,event):
    p=Path(path);p.parent.mkdir(parents=True,exist_ok=True);data=(json.dumps(event,separators=(",",":"))+"\n").encode();fd=os.open(str(p),os.O_WRONLY|os.O_CREAT|os.O_APPEND,0o600)
    try:os.write(fd,data)
    finally:os.close(fd)
def read(path,max_bytes=1048576):
    p=Path(path)
    if not p.exists():return []
    with p.open("rb") as f:
        f.seek(0,2);size=f.tell();f.seek(max(0,size-max_bytes));raw=f.read()
    if size>max_bytes:raw=raw.split(b"\n",1)[-1]
    out=[]
    for line in raw.splitlines():
        try:
            x=json.loads(line)
            if isinstance(x,dict) and x.get("v",0)<=1:out.append(x)
        except Exception:pass
    return out
def last(path,kind=None,tag=None):
    for x in reversed(read(path)):
        if kind and x.get("kind")!=kind:continue
        if tag and tag not in x.get("tags",[]):continue
        return x
    return None
def prune(dir_,days=14):
    cutoff=time.time()-days*86400;n=0;p=Path(dir_)
    if not p.exists():return 0
    for f in p.glob("*.jsonl"):
        try:
            if f.stat().st_mtime<cutoff:f.unlink();n+=1
        except OSError:pass
    return n
