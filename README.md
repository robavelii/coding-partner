# Agentic Coding Assistant

A local-first agentic coding assistant that can build complete applications. Supports Ollama (local), OpenRouter, and HuggingFace providers.

### Setup
1. Python 3.10+
2. Create venv and install deps:
```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
# or
pip install -e .[test]
```
3. Providers:
	- Ollama (local): install Ollama and pull a model
		```bash
		ollama pull deepseek-coder:6.7b
		```
	- OpenRouter (cloud): set API key
		```bash
		export OPENROUTER_API_KEY=your_key_here
		```
	- HuggingFace (cloud): set API key
		```bash
		export HF_TOKEN=your_key_here
		```
4. Configure provider and model in `config/config.yaml` (or override via CLI).

### Usage

- **Ollama (local)**:
```bash
agentic-coder -m "Create a Python web app"
```

- **HuggingFace (recommended for coding)**:
```bash
export HF_TOKEN=your_key_here
agentic-coder --provider huggingface --model "Qwen/Qwen2.5-Coder-7B-Instruct:nscale" -m "Build a FastAPI todo app"
```

- **OpenRouter**:
```bash
export OPENROUTER_API_KEY=your_key_here
agentic-coder --provider openrouter --model z-ai/glm-4.6 -m "Help refactor this function"
```

- **With context files**:
```bash
agentic-coder --ctx src/main.py --ctx requirements.txt -m "Add authentication"
```

- **Interactive mode**:
```bash
agentic-coder --provider huggingface
```

### Configuration

`config/config.yaml`:
```yaml
ollama:
  host: http://127.0.0.1:11434
  model: deepseek-coder:6.7b
  timeout_seconds: 60
openrouter:
  base_url: https://openrouter.ai/api/v1
  model: z-ai/glm-4.6
  api_key_env: OPENROUTER_API_KEY
  timeout_seconds: 60
huggingface:
  base_url: https://router.huggingface.co/v1
  model: Qwen/Qwen2.5-Coder-7B-Instruct:nscale
  api_key_env: HF_TOKEN
  timeout_seconds: 60
agent:
  max_tokens: 2048
  reflection: true
  provider: ollama  # ollama, openrouter, or huggingface
  tool_allowlist: [fs_read, fs_write, fs_list, shell_run, docs_lookup]
security:
  shell_blocklist: ["rm", "shutdown", "reboot"]
  read_only_paths: []
```

### Available Tools

The agent can:
- **fs_read**: Read files and directories
- **fs_write**: Create/modify files  
- **fs_list**: Browse directory structure
- **shell_run**: Execute commands (safe commands only)
- **docs_lookup**: Search documentation

### Development
- Tests: `pytest -q`
- Entry point for debugging: `python -m agentic_coder.ui.cli`
- Install globally: Add to PATH or create symlink

### Current Status

✅ **Working**: Basic file creation, simple projects  
⚠️ **Limited**: Complex multi-file projects (see ROADMAP.md)  
🔧 **In Progress**: Better tool execution, project templates

### Architecture
- `src/agentic_coder/agent/core.py` – core execution loop
- `src/agentic_coder/model/` – provider clients (Ollama, OpenRouter, HuggingFace)
- `src/agentic_coder/tools/` – extensible tool system
- `src/agentic_coder/ui/cli.py` – command-line interface
- `src/agentic_coder/prompting/system_prompts.py` – model prompts
- `src/agentic_coder/config.py` – configuration management

### Documentation
- `USAGE_GUIDE.md` – Detailed usage examples
- `ROADMAP.md` – Planned improvements and features

### License
MIT
