import shlex
import subprocess
from typing import Dict, Any, List
from .base import Tool, ToolResult


class ShellRun(Tool):
	name = "shell_run"

	def __init__(self, blocklist: List[str] | None = None, timeout_seconds: int = 30) -> None:
		self.blocklist = set((blocklist or []))
		self.timeout = timeout_seconds

	def _is_blocked(self, cmd: str) -> bool:
		tokens = shlex.split(cmd)
		return any(tok in self.blocklist for tok in tokens)

	def run(self, args: Dict[str, Any]) -> ToolResult:
		cmd = args.get("cmd", "")
		cwd = args.get("cwd")
		if not cmd:
			return ToolResult(success=False, output="", error="Missing cmd")
		if self._is_blocked(cmd):
			return ToolResult(success=False, output="", error="Command blocked by policy")
		try:
			proc = subprocess.run(cmd, shell=True, capture_output=True, text=True, cwd=cwd, timeout=self.timeout)
			out = proc.stdout.strip()
			err = proc.stderr.strip()
			success = proc.returncode == 0
			return ToolResult(success=success, output=out if success else err)
		except subprocess.TimeoutExpired:
			return ToolResult(success=False, output="", error="Command timed out")
		except Exception as e:
			return ToolResult(success=False, output="", error=str(e))
