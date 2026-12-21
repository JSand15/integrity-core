import re
from dataclasses import dataclass
@dataclass(frozen=True)
class Claim:
    family:str
    text:str
    files:tuple=()
    value:object=None
_PATTERNS={"tests_pass":r"\b(?:tests?|test suite|pytest|checks?)\b.*\b(?:passed|pass|green|successful)\b","fixed":r"\b(?:fixed|resolved|corrected|patched)\b","done":r"\b(?:done|finished|completed)\b","works":r"\b(?:works|working|operational)\b","verified":r"\bverified\b","deployed":r"\bdeployed\b"}
def extract_claims(text):
    clean=re.sub(r"```.*?```"," ",text,flags=re.S);out=[]
    for s in re.split(r"(?<=[.!?])\s+",clean):
        if not s.strip() or re.search(r"\b(?:not|never|will|would|could|should|if)\b",s,re.I):continue
        for fam,pat in _PATTERNS.items():
            if re.search(pat,s,re.I):out.append(Claim(fam,s.strip()))
    return out
