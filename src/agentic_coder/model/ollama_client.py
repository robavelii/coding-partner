import json
from typing import Any, Dict, Generator, Optional

import httpx
from pydantic import BaseModel


class OllamaResponse(BaseModel):
	model: str
	response: str
	created_at: Optional[str] = None
	done: Optional[bool] = None
	context: Optional[Any] = None


class OllamaClient:
	def __init__(self, host: str, model: str, timeout_seconds: int = 60) -> None:
		self.host = host.rstrip("/")
		self.model = model
		self.timeout = timeout_seconds
		self._client = httpx.Client(timeout=self.timeout)

	def generate(self, prompt: str, system: Optional[str] = None, stream: bool = False, options: Optional[Dict[str, Any]] = None) -> str:
		payload: Dict[str, Any] = {
			"model": self.model,
			"prompt": prompt,
			"stream": stream,
		}
		if system:
			payload["system"] = system
		if options:
			payload["options"] = options
		try:
			resp = self._client.post(f"{self.host}/api/generate", json=payload)
			resp.raise_for_status()
			if stream:
				# For non-stream callers, this returns concatenated text
				text_parts = []
				for part in self.stream_generate(prompt=prompt, system=system, options=options):
					text_parts.append(part.get("response", ""))
				return "".join(text_parts)
			return resp.json().get("response", "")
		except httpx.RequestError as e:
			raise RuntimeError(f"Ollama connection error: {e}") from e
		except httpx.HTTPStatusError as e:
			raise RuntimeError(f"Ollama HTTP error {e.response.status_code}: {e.response.text}") from e

	def stream_generate(self, prompt: str, system: Optional[str] = None, options: Optional[Dict[str, Any]] = None) -> Generator[Dict[str, Any], None, None]:
		payload: Dict[str, Any] = {
			"model": self.model,
			"prompt": prompt,
			"stream": True,
		}
		if system:
			payload["system"] = system
		if options:
			payload["options"] = options
		with httpx.stream("POST", f"{self.host}/api/generate", json=payload, timeout=self.timeout) as r:
			r.raise_for_status()
			for line in r.iter_lines():
				if not line:
					continue
				try:
					obj = json.loads(line)
					yield obj
				except json.JSONDecodeError:
					continue

	def chat(self, messages: Any, stream: bool = False, options: Optional[Dict[str, Any]] = None) -> str:
		payload: Dict[str, Any] = {
			"model": self.model,
			"messages": messages,
			"stream": stream,
		}
		if options:
			payload["options"] = options
		try:
			resp = self._client.post(f"{self.host}/api/chat", json=payload)
			resp.raise_for_status()
			if stream:
				text_parts = []
				for part in self.stream_chat(messages=messages, options=options):
					text_parts.append(part.get("message", {}).get("content", ""))
				return "".join(text_parts)
			return resp.json().get("message", {}).get("content", "")
		except httpx.RequestError as e:
			raise RuntimeError(f"Ollama connection error: {e}") from e
		except httpx.HTTPStatusError as e:
			raise RuntimeError(f"Ollama HTTP error {e.response.status_code}: {e.response.text}") from e

	def stream_chat(self, messages: Any, options: Optional[Dict[str, Any]] = None) -> Generator[Dict[str, Any], None, None]:
		payload: Dict[str, Any] = {
			"model": self.model,
			"messages": messages,
			"stream": True,
		}
		if options:
			payload["options"] = options
		with httpx.stream("POST", f"{self.host}/api/chat", json=payload, timeout=self.timeout) as r:
			r.raise_for_status()
			for line in r.iter_lines():
				if not line:
					continue
				try:
					obj = json.loads(line)
					yield obj
				except json.JSONDecodeError:
					continue
