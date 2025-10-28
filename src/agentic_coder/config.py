import os
import yaml
from typing import List, Optional
from pydantic import BaseModel, Field


class OllamaConfig(BaseModel):
	host: str = Field(default="http://127.0.0.1:11434")
	model: str = Field(default="deepseek-coder:6.7b")
	timeout_seconds: int = Field(default=60, ge=1)


class OpenRouterConfig(BaseModel):
	base_url: str = Field(default="https://openrouter.ai/api/v1")
	model: str = Field(default="z-ai/glm-4.6")
	# API key is read from env by default for security
	api_key_env: str = Field(default="OPENROUTER_API_KEY")
	timeout_seconds: int = Field(default=60, ge=1)


class HuggingFaceConfig(BaseModel):
	base_url: str = Field(default="https://router.huggingface.co/v1")
	model: str = Field(default="microsoft/Phi-3-mini-4k-instruct")
	api_key_env: str = Field(default="HF_TOKEN")
	timeout_seconds: int = Field(default=60, ge=1)


class AgentConfig(BaseModel):
	max_tokens: int = Field(default=2048, ge=256)
	reflection: bool = Field(default=True)
	provider: str = Field(default="ollama")  # "ollama", "openrouter", or "huggingface"
	tool_allowlist: List[str] = Field(default_factory=lambda: [
		"fs_read",
		"fs_write",
		"fs_list",
		"shell_run",
		"docs_lookup",
	])


class SecurityConfig(BaseModel):
	shell_blocklist: List[str] = Field(default_factory=lambda: ["rm", "shutdown", "reboot"])
	read_only_paths: List[str] = Field(default_factory=list)


class AppConfig(BaseModel):
	ollama: OllamaConfig = Field(default_factory=OllamaConfig)
	openrouter: OpenRouterConfig = Field(default_factory=OpenRouterConfig)
	huggingface: HuggingFaceConfig = Field(default_factory=HuggingFaceConfig)
	agent: AgentConfig = Field(default_factory=AgentConfig)
	security: SecurityConfig = Field(default_factory=SecurityConfig)


DEFAULT_CONFIG_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), "config", "config.yaml")


def load_config(path: Optional[str] = None) -> AppConfig:
	config_path = path or os.getenv("AGENTIC_CODER_CONFIG", DEFAULT_CONFIG_PATH)
	if not os.path.exists(config_path):
		return AppConfig()
	with open(config_path, "r", encoding="utf-8") as f:
		data = yaml.safe_load(f) or {}
	return AppConfig(**data)
