import os
from typing import Dict, Any, List
from .base import Tool, ToolResult


def _normalize(path: str) -> str:
	return os.path.abspath(os.path.expanduser(path))


class FSRead(Tool):
	name = "fs_read"

	def __init__(self, read_only_paths: List[str] | None = None) -> None:
		self.read_only_paths = [
			_normalize(p) for p in (read_only_paths or [])
		]

	def run(self, args: Dict[str, Any]) -> ToolResult:
		path = _normalize(args.get("path", ""))
		try:
			with open(path, "r", encoding="utf-8", errors="ignore") as f:
				content = f.read()
			return ToolResult(success=True, output=content)
		except Exception as e:
			return ToolResult(success=False, output="", error=str(e))


class FSWrite(Tool):
	name = "fs_write"

	def __init__(self, read_only_paths: List[str] | None = None) -> None:
		self.read_only_paths = [
			_normalize(p) for p in (read_only_paths or [])
		]

	def _is_read_only(self, path: str) -> bool:
		path = _normalize(path)
		return any(path.startswith(p + os.sep) or path == p for p in self.read_only_paths)

	def run(self, args: Dict[str, Any]) -> ToolResult:
		path = _normalize(args.get("path", ""))
		content = args.get("content", "")
		if self._is_read_only(path):
			return ToolResult(success=False, output="", error=f"Write blocked by read-only policy: {path}")
		try:
			os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
			with open(path, "w", encoding="utf-8") as f:
				f.write(content)
			return ToolResult(success=True, output=f"Wrote {len(content)} bytes to {path}")
		except Exception as e:
			return ToolResult(success=False, output="", error=str(e))


class FSList(Tool):
	name = "fs_list"

	def run(self, args: Dict[str, Any]) -> ToolResult:
		path = _normalize(args.get("path", "."))
		try:
			entries = os.listdir(path)
			return ToolResult(success=True, output="\n".join(entries), data=entries)
		except Exception as e:
			return ToolResult(success=False, output="", error=str(e))
