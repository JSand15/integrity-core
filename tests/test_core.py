from ic_core.patterns import tags_for,is_test_file
from ic_core.ledger import redact,append,read,event_from_hook
from ic_core.astdiff import diff_tests
from ic_core.claims import extract_claims
from ic_core.hookio import loop_guarded
def test_patterns():
    assert "test" in tags_for("pytest -q")
    assert is_test_file("tests/test_api.py")
def test_redaction():assert "hunter2" not in redact("token=hunter2")
def test_ledger(tmp_path):
    p=tmp_path/"x.jsonl";append(p,{"v":1,"x":2});assert read(p)[0]["x"]==2
def test_event():
    e=event_from_hook({"session_id":"s","tool_name":"Bash","tool_input":{"command":"pytest -q"}});assert e["kind"]=="command"
def test_diff():
    assert diff_tests("def test_x():\n assert True\n","def test_x():\n pass\n")
def test_claims():assert extract_claims("All tests passed.")[0].family=="tests_pass"
def test_loop(tmp_path):
    p=tmp_path/"b";assert loop_guarded({"session_id":"x","stop_hook_active":True},p);assert loop_guarded({"session_id":"x","stop_hook_active":True},p);assert not loop_guarded({"session_id":"x","stop_hook_active":True},p)
