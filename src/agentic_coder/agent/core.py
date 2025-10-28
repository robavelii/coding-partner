from __future__ import annotations
from typing import Any, Dict, List, Optional
import logging
import os
import json
from ..config import AppConfig
from ..model.ollama_client import OllamaClient
from ..model.openrouter_client import OpenRouterClient
from ..model.huggingface_client import HuggingFaceClient
from ..tools.base import ToolRegistry, ToolRequest, ToolResult
from ..prompting.system_prompts import SYSTEM_PERSONA, build_context_intro, budgeted_context, FEWSHOTS

logger = logging.getLogger(__name__)


class AgentState:
	def __init__(self) -> None:
		self.history: List[Dict[str, str]] = []

	def add_user(self, content: str) -> None:
		self.history.append({"role": "user", "content": content})

	def add_assistant(self, content: str) -> None:
		self.history.append({"role": "assistant", "content": content})


class Agent:
	def __init__(self, config: AppConfig, tools: ToolRegistry) -> None:
		self.config = config
		self.tools = tools
		self.state = AgentState()
		provider = config.agent.provider.lower()
		if provider == "openrouter":
			api_key = os.getenv(config.openrouter.api_key_env, "")
			if not api_key:
				raise RuntimeError(f"Missing OpenRouter API key in env '{config.openrouter.api_key_env}'")
			self.client = OpenRouterClient(
				base_url=config.openrouter.base_url,
				model=config.openrouter.model,
				api_key=api_key,
				timeout_seconds=config.openrouter.timeout_seconds,
			)
		elif provider == "huggingface":
			api_key = os.getenv(config.huggingface.api_key_env, "")
			if not api_key:
				raise RuntimeError(f"Missing HuggingFace API key in env '{config.huggingface.api_key_env}'")
			self.client = HuggingFaceClient(
				base_url=config.huggingface.base_url,
				model=config.huggingface.model,
				api_key=api_key,
				timeout_seconds=config.huggingface.timeout_seconds,
			)
		else:
			self.client = OllamaClient(
				host=config.ollama.host,
				model=config.ollama.model,
				timeout_seconds=config.ollama.timeout_seconds,
			)

	def _build_prompt(self, user_input: str, context_parts: Optional[List[str]] = None) -> List[Dict[str, str]]:
		intro = build_context_intro()
		ctx = budgeted_context((context_parts or []), max_chars=6000)
		fs = "\n\n".join(FEWSHOTS)
		system = f"{SYSTEM_PERSONA}\n\n{intro}"
		messages = [
			{"role": "system", "content": system},
		]
		if ctx:
			messages.append({"role": "system", "content": f"Context:\n{ctx}"})
		if fs:
			messages.append({"role": "system", "content": f"Examples:\n{fs}"})
		messages.extend(self.state.history[-8:])
		messages.append({"role": "user", "content": user_input})
		return messages

	def _maybe_parse_tool(self, text: str) -> Optional[ToolRequest]:
		try:
			import re
			# Look for Tool(name){...} pattern with proper brace matching
			pattern = r'Tool\(([^)]+)\)\{'
			match = re.search(pattern, text)
			if match:
				name = match.group(1)
				start_pos = match.end() - 1  # Position of opening brace
				brace_count = 0
				for i, char in enumerate(text[start_pos:]):
					if char == '{':
						brace_count += 1
					elif char == '}':
						brace_count -= 1
						if brace_count == 0:
							args_str = text[start_pos:start_pos + i + 1]
							args = json.loads(args_str)
							return ToolRequest(name=name, args=args)
		except Exception as e:
			logger.debug(f"Tool parsing failed: {e}")
			return None
		return None

	def chat(self, user_input: str, context_parts: Optional[List[str]] = None) -> str:
		messages = self._build_prompt(user_input, context_parts)
		try:
			reply = self.client.chat(messages)
		except Exception as e:
			logger.exception("Model error")
			return f"Model error: {e}"
		tool_req = self._maybe_parse_tool(reply)
		if tool_req:
			tool_result: ToolResult = self.tools.run(tool_req)
			reflection_note = "Success" if tool_result.success else f"Failed: {tool_result.error}"
			followup = (
				f"Tool result for {tool_req.name}:\n{tool_result.output}\n\n"
				f"Next: {reflection_note}. Provide the final answer or ask for clarification."
			)
			messages.append({"role": "assistant", "content": reply})
			messages.append({"role": "user", "content": followup})
			try:
				return self.client.chat(messages)
			except Exception as e:
				logger.exception("Model error after tool use")
				return f"Model error after tool use: {e}"
		return reply
