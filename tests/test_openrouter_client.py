from agentic_coder.model.openrouter_client import OpenRouterClient


class DummyResp:
	def __init__(self, data, status_code=200):
		self._data = data
		self.status_code = status_code

	def json(self):
		return self._data

	def raise_for_status(self):
		if self.status_code >= 400:
			raise Exception("bad")


class DummyClient:
	def __init__(self, data):
		self.data = data

	def post(self, url, json=None):
		return DummyResp(self.data)


def test_openrouter_chat(monkeypatch):
	client = OpenRouterClient(base_url="https://openrouter.ai/api/v1", model="z-ai/glm-4.6", api_key="x")
	client._client = DummyClient({
		"choices": [
			{"message": {"content": "hi"}}
		]
	})
	assert client.chat([{"role": "user", "content": "hello"}]) == "hi"
