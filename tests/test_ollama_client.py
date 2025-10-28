import json
from types import SimpleNamespace
from agentic_coder.model.ollama_client import OllamaClient


class DummyResponse:
	def __init__(self, data, status_code=200):
		self._data = data
		self.status_code = status_code
		self.text = json.dumps(data)

	def json(self):
		return self._data

	def raise_for_status(self):
		if self.status_code >= 400:
			raise Exception("HTTP error")


class DummyClient:
	def __init__(self, data):
		self.data = data

	def post(self, url, json=None):
		return DummyResponse(self.data)


def test_generate_basic(monkeypatch):
	oc = OllamaClient(host="http://localhost:11434", model="test")
	oc._client = DummyClient({"response": "ok"})
	assert oc.generate("hi") == "ok"
