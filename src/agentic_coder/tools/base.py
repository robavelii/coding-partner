from __future__ import annotations
from typing import Any, Callable, Dict, Optional
from pydantic import BaseModel


class ToolRequest(BaseModel):
	name: str
	args: Dict[str, Any] = {}


class ToolResult(BaseModel):
	success: bool
	output: str
	data: Optional[Any] = None
	error: Optional[str] = None


class Tool:
	name: str = ""

	def run(self, args: Dict[str, Any]) -> ToolResult:
		raise NotImplementedError


class ToolRegistry:
	def __init__(self, allowlist: Optional[list[str]] = None) -> None:
		self._tools: Dict[str, Tool] = {}
		self._allowlist = set(allowlist or [])

	def register(self, tool: Tool) -> None:
		self._tools[tool.name] = tool

	def is_allowed(self, name: str) -> bool:
		return not self._allowlist or (name in self._allowlist)

	def run(self, req: ToolRequest) -> ToolResult:
		if not self.is_allowed(req.name):
			return ToolResult(success=False, output="", error=f"Tool '{req.name}' not allowed")
		tool = self._tools.get(req.name)
		if not tool:
			return ToolResult(success=False, output="", error=f"Tool '{req.name}' not found")
		return tool.run(req.args)
