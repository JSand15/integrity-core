import json
from datetime import datetime,timezone
def evidence_table(rows,limit=20):
    rows=rows[:limit]
    if not rows:return "(no evidence)"
    out=["| Claim | Evidence | Status |","|---|---|---|"]
    for r in rows:out.append("| "+" | ".join(str(r.get(k,"")) for k in ("claim","evidence","status"))+" |")
    return "\n".join(out)
def to_json(obj):return json.dumps(obj,indent=2,sort_keys=True)
def short_time(value=None):
    if not value:return "unknown"
    try:return datetime.fromisoformat(value.replace("Z","+00:00")).astimezone(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    except ValueError:return value[:32]
