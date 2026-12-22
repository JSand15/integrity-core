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

import pytest
@pytest.mark.parametrize("cmd",["GITHUB_TOKEN=hunter2 make","export API_KEY='hunter2'","curl -H 'Authorization: Bearer hunter2' x","tool --password hunter2","git clone https://me:hunter2@example.com/r","echo ghp_hunter2hunter2",'{"password": "hunter2"}',"AWS_SECRET_ACCESS_KEY=hunter2"])
def test_redaction_forms(cmd):
    out=redact(cmd);assert "hunter2" not in out and "[REDACTED]" in out
@pytest.mark.parametrize("cmd",["pytest tests/test_keys.py -q","python monkey.py --fast 10","git commit -m 'compass: fix'"])
def test_redaction_leaves_normal_commands(cmd):assert redact(cmd)==cmd
def test_error_text_is_redacted():
    e=event_from_hook({"tool_input":{"command":"x"},"error":"Exit code 1 token=hunter2"});assert "hunter2" not in str(e)
def test_tags_match_whole_words():
    assert tags_for("cmake .")==[] and tags_for("echo majestic")==[]
    assert tags_for("make")==["build"] and "test" in tags_for("cd app && npm test")
