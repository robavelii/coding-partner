import os
from agentic_coder.tools.fs import FSRead, FSWrite, FSList
from agentic_coder.tools.shell import ShellRun


def test_fs_write_read(tmp_path):
	p = tmp_path / "a.txt"
	w = FSWrite()
	r = w.run({"path": str(p), "content": "hello"})
	assert r.success
	reader = FSRead()
	r2 = reader.run({"path": str(p)})
	assert r2.success and r2.output == "hello"


def test_fs_list(tmp_path):
	os.makedirs(tmp_path, exist_ok=True)
	l = FSList()
	r = l.run({"path": str(tmp_path)})
	assert r.success


def test_shell_blocklist():
	sh = ShellRun(blocklist=["rm"]) 
	r = sh.run({"cmd": "rm -rf /"})
	assert not r.success and "blocked" in (r.error or "")
