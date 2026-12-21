import json, os, sys
from pathlib import Path

def read_input():
    try:
        value=json.load(sys.stdin)
        return value if isinstance(value,dict) else {}
    except Exception:
        return {}

def _emit(obj):
    sys.stdout.write(json.dumps(obj,separators=(",",":"))+"\n")
    sys.stdout.flush()
    raise SystemExit(0)

def allow(): raise SystemExit(0)
def ask(reason,event="PreToolUse"):
    if event=="PreToolUse":
        _emit({"hookSpecificOutput":{"hookEventName":event,"permissionDecision":"ask","permissionDecisionReason":str(reason)}})
    _emit({"hookSpecificOutput":{"hookEventName":event,"additionalContext":str(reason)}})
def deny(reason):
    _emit({"hookSpecificOutput":{"hookEventName":"PreToolUse","permissionDecision":"deny","permissionDecisionReason":str(reason)}})
def block(reason): _emit({"decision":"block","reason":str(reason)})
def add_context(text,event="PreToolUse"):
    _emit({"hookSpecificOutput":{"hookEventName":event,"additionalContext":str(text)}})
def killed(plugin_switch=None):
    return os.environ.get(plugin_switch or "","")=="1" or os.environ.get("INTEGRITY_OFF")=="1"
def loop_guarded(inp,budget_path,max_blocks=2):
    if not inp.get("stop_hook_active"): return True
    p=Path(budget_path); sid=str(inp.get("session_id") or "unknown")
    try: state=json.loads(p.read_text()) if p.exists() else {}
    except Exception: state={}
    if state.get(sid,0)>=max_blocks: return False
    state[sid]=int(state.get(sid,0))+1
    p.parent.mkdir(parents=True,exist_ok=True); p.write_text(json.dumps(state))
    return True
def safe_main(fn,log_dir):
    try:
        fn(read_input()); allow()
    except SystemExit: raise
    except Exception as exc:
        try:
            p=Path(log_dir); p.mkdir(parents=True,exist_ok=True)
            with (p/"errors.log").open("a",encoding="utf-8") as f:
                f.write(type(exc).__name__+": "+str(exc).replace("\n"," ")[:500]+"\n")
        except Exception: pass
        allow()
