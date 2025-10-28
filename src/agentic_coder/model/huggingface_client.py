from typing import Any, Dict, Optional
import httpx


class HuggingFaceClient:
	def __init__(self, base_url: str, model: str, api_key: str, timeout_seconds: int = 60) -> None:
		self.base_url = base_url.rstrip("/")
		self.model = model
		self.api_key = api_key
		self.timeout = timeout_seconds
		self._client = httpx.Client(timeout=self.timeout, headers={
			"Authorization": f"Bearer {self.api_key}",
			"Content-Type": "application/json",
		})

	def chat(self, messages: Any, stream: bool = False, options: Optional[Dict[str, Any]] = None) -> str:
		# Use OpenAI-compatible chat completions API
		payload: Dict[str, Any] = {
			"model": self.model,
			"messages": messages,
		}
		if options:
			payload.update(options)
		
		resp = self._client.post(f"{self.base_url}/chat/completions", json=payload)
		resp.raise_for_status()
		data = resp.json()
		choices = data.get("choices", [])
		if not choices:
			return ""
		return choices[0].get("message", {}).get("content", "")