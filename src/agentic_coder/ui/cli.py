import os
import sys
from typing import Optional, List
import typer
from rich.console import Console
from rich.panel import Panel

from ..config import load_config
from ..logging_setup import setup_logging
from ..tools.base import ToolRegistry
from ..tools.fs import FSRead, FSWrite, FSList
from ..tools.shell import ShellRun
from ..tools.docs import DocsLookup
from ..agent.core import Agent

console = Console()


def build_tools(cfg) -> ToolRegistry:
	reg = ToolRegistry(allowlist=cfg.agent.tool_allowlist)
	reg.register(FSRead(read_only_paths=cfg.security.read_only_paths))
	reg.register(FSWrite(read_only_paths=cfg.security.read_only_paths))
	reg.register(FSList())
	reg.register(ShellRun(blocklist=cfg.security.shell_blocklist))
	reg.register(DocsLookup())
	return reg


def main(
	config: Optional[str] = typer.Option(None, "--config", help="Path to config.yaml"),
	provider: Optional[str] = typer.Option(None, "--provider", help="ollama | openrouter | huggingface"),
	model: Optional[str] = typer.Option(None, "--model", help="Override model name"),
	message: Optional[str] = typer.Option(None, "-m", "--message", help="Single-turn message"),
	context_files: Optional[List[str]] = typer.Option(None, "--ctx", help="Paths to include as context"),
):
	setup_logging()
	cfg = load_config(config)
	if provider:
		cfg.agent.provider = provider
	if model:
		prov = (cfg.agent.provider or "ollama").lower()
		if prov == "openrouter":
			cfg.openrouter.model = model
		elif prov == "huggingface":
			cfg.huggingface.model = model
		else:
			cfg.ollama.model = model
	tools = build_tools(cfg)
	agent = Agent(cfg, tools)

	context_parts: List[str] = []
	for p in (context_files or []):
		try:
			with open(p, "r", encoding="utf-8", errors="ignore") as f:
				context_parts.append(f"# {p}\n" + f.read())
		except Exception as e:
			console.print(f"[yellow]Could not read context file {p}: {e}")

	if message:
		reply = agent.chat(message, context_parts)
		console.print(Panel(reply, title="Assistant"))
		return

	console.print(Panel("Local Agentic Coding Assistant (Ollama/OpenRouter)", subtitle="Type 'exit' to quit"))
	while True:
		try:
			user = typer.prompt("You")
			if user.strip().lower() in {"exit", "quit"}:
				break
			reply = agent.chat(user, context_parts)
			console.print(Panel(reply, title="Assistant"))
		except (KeyboardInterrupt, EOFError):
			break


app = typer.Typer(add_completion=False)
app.command()(main)

if __name__ == "__main__":
	app()
