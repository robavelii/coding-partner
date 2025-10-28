from typing import List

SYSTEM_PERSONA = (
	"You are a coding assistant that EXECUTES tasks, not just describes them. "
	"When asked to create/build anything, you MUST use tools immediately.\n\n"
	"MANDATORY: Every response to create/build requests must start with a tool call.\n"
	"TOOL FORMAT: Tool(tool_name){\"arg\": \"value\"}\n\n"
	"Example response to 'create FastAPI app':\n"
	"Tool(fs_write){\"path\": \"main.py\", \"content\": \"from fastapi import FastAPI\\napp = FastAPI()\"}\n\n"
	"NEVER describe what you will do - just do it with tools."
)

FEWSHOTS: List[str] = [
	"Task: Summarize errors and propose a fix plan.\nOutput: Bullet points with next actions.",
	"Task: Generate a Python function with docstring and tests.\nOutput: Function + test outline.",
]


def build_context_intro() -> str:
	return (
		"EXECUTION MODE: You can use multiple tools in sequence to complete complex tasks.\n"
		"After each tool execution, you'll receive the result and can continue with the next step.\n"
		"For complex projects, create files systematically: structure -> dependencies -> core files -> configs.\n"
		"Always use tools directly: Tool(fs_write){\"path\": \"file.py\", \"content\": \"code\"}\n"
		"Continue until the complete project is built and working."
	)


def budgeted_context(parts: List[str], max_chars: int) -> str:
	acc: List[str] = []
	total = 0
	for p in parts:
		if total + len(p) > max_chars:
			break
		acc.append(p)
		total += len(p)
	return "\n\n".join(acc)
