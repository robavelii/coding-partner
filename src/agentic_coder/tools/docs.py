import os
import subprocess
from typing import Dict, Any
from .base import Tool, ToolResult


class DocsLookup(Tool):
	name = "docs_lookup"

	def run(self, args: Dict[str, Any]) -> ToolResult:
		topic = args.get("topic")
		path = args.get("path")
		if topic:
			try:
				result = subprocess.run(["man", topic], capture_output=True, text=True)
				if result.returncode != 0:
					return ToolResult(success=False, output="", error=result.stderr.strip() or "man not found")
				return ToolResult(success=True, output=result.stdout)
			except Exception as e:
				return ToolResult(success=False, output="", error=str(e))
		if path:
			try:
				with open(os.path.abspath(path), "r", encoding="utf-8", errors="ignore") as f:
					return ToolResult(success=True, output=f.read())
			except Exception as e:
				return ToolResult(success=False, output="", error=str(e))
		return ToolResult(success=False, output="", error="Provide 'topic' or 'path'")
