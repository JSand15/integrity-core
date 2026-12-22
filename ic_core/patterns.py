import json,re
from pathlib import Path
TEST_COMMANDS=("pytest","python -m pytest","uv run pytest","poetry run pytest","tox","nox","npm test","pnpm test","yarn test","bun test","vitest","jest","mocha","go test","cargo test","dotnet test","mvn test","gradle test","rspec","phpunit","make test","just test")
BUILD_COMMANDS=("tsc","npm run build","cargo build","go build","python -m build","uv build","make")
LINT_COMMANDS=("ruff","flake8","mypy","pyright","eslint","biome")
def _strip_env(s):
    s=re.sub(r"^((?:[A-Za-z_][A-Za-z0-9_]*=[^\s]+\s+)+)","",s.strip())
    return re.sub(r"^cd\s+[^&;]+&&\s*","",s).strip()
def _has(s,phrases):
    # whole words only, so "make" does not match "cmake" and "jest" does not match "majestic"
    return any(re.search(r"(?<![\w./-])"+re.escape(x)+r"(?![\w-])",s) for x in phrases)
def tags_for(command):
    s=_strip_env(command).lower(); out=[]
    if _has(s,TEST_COMMANDS): out.append("test")
    if _has(s,BUILD_COMMANDS): out.append("build")
    if _has(s,LINT_COMMANDS): out.append("lint")
    return out
def is_test_file(path):
    p=re.sub(r"^(?:\./)+","",path.replace("\\","/")); n=p.rsplit("/",1)[-1]
    return n.startswith("test_") or n.endswith(("_test.py",".test.js",".test.ts",".spec.js",".spec.ts")) or p.startswith(("tests/","test/"))
def is_config_file(path):
    return path.replace("\\","/").lstrip("./").rsplit("/",1)[-1] in {"pyproject.toml","pytest.ini","tox.ini","setup.cfg","package.json","tsconfig.json"}
def load_overrides(project_dir):
    p=Path(project_dir)/".integrity.json"
    try:
        x=json.loads(p.read_text()) if p.exists() else {}
        return x if isinstance(x,dict) else {}
    except Exception: return {}
