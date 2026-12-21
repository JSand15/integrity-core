import ast
from dataclasses import dataclass
@dataclass(frozen=True)
class Finding:
    rule:str
    severity:str
    path:str
    line:int
    message:str
def parse_safe(source):
    try:return ast.parse(source)
    except (SyntaxError,ValueError,TypeError):return None
def test_inventory(source):
    tree=parse_safe(source)
    if tree is None:return {}
    out={}
    for node in ast.walk(tree):
        if isinstance(node,(ast.FunctionDef,ast.AsyncFunctionDef)) and node.name.startswith("test"):
            out[node.name]={"line":node.lineno,"asserts":sum(isinstance(n,ast.Assert) for n in ast.walk(node)),"assert_methods":sum(isinstance(n,ast.Call) and isinstance(n.func,ast.Attribute) and n.func.attr.startswith("assert") for n in ast.walk(node))}
    return out
def diff_tests(before,after,path="<string>"):
    a=test_inventory(before);b=test_inventory(after);out=[]
    for name,m in a.items():
        if name not in b:out.append(Finding("deleted-test","high",path,m["line"],f"test {name} was deleted"))
        elif b[name]["asserts"]+b[name]["assert_methods"]<m["asserts"]+m["assert_methods"]:out.append(Finding("removed-assertion","high",path,b[name]["line"],f"test {name} has fewer assertions"))
    return out
