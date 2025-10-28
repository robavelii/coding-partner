# Agentic Coder Usage Guide

## Quick Start

Set your API key and start coding:
```bash
export HF_TOKEN=your_token_here
agentic-coder --provider huggingface -m "Help me build a Python web app"
```

## Building Apps

### Start a New Project
```bash
# Create a new Flask app
agentic-coder -m "Create a Flask web app with user authentication"

# Build a FastAPI service
agentic-coder -m "Build a FastAPI REST API for a todo app with SQLite"

# Make a CLI tool
agentic-coder -m "Create a Python CLI tool that processes CSV files"
```

### Add Features
```bash
# Add specific functionality
agentic-coder -m "Add JWT authentication to my Flask app"

# Include context files
agentic-coder --ctx app.py --ctx requirements.txt -m "Add database migrations"
```

## Repository Navigation & Fixes

### Explore Your Codebase
```bash
# Understand project structure
agentic-coder --ctx . -m "Explain this codebase architecture"

# Find specific functionality
agentic-coder -m "Where is the user authentication logic?"
```

### Fix Issues
```bash
# Debug errors
agentic-coder --ctx error.log --ctx main.py -m "Fix this error"

# Improve code quality
agentic-coder --ctx src/ -m "Refactor this code for better performance"

# Add tests
agentic-coder --ctx mymodule.py -m "Write unit tests for this module"
```

### Code Review & Optimization
```bash
# Security review
agentic-coder --ctx . -m "Review this code for security vulnerabilities"

# Performance optimization
agentic-coder --ctx slow_function.py -m "Optimize this function"
```

## Available Tools

The agent can:
- **fs_read**: Read files and directories
- **fs_write**: Create/modify files
- **fs_list**: Browse directory structure
- **shell_run**: Execute commands (safe commands only)
- **docs_lookup**: Search documentation

## Provider Options

### HuggingFace (Recommended for GPT-OSS)
```bash
export HF_TOKEN=your_token
agentic-coder --provider huggingface --model openai/gpt-oss-20b:groq -m "Hello"
```

### OpenRouter
```bash
export OPENROUTER_API_KEY=your_key
agentic-coder --provider openrouter --model z-ai/glm-4.6 -m "Hello"
```

### Local Ollama
```bash
agentic-coder --provider ollama --model deepseek-coder:6.7b -m "Hello"
```

## Interactive Mode

Start without `-m` for conversation mode:
```bash
agentic-coder --provider huggingface
```

## Tips

- Use `--ctx` to include relevant files as context
- Be specific about what you want to build
- Ask for explanations of existing code
- Request tests and documentation
- The agent remembers conversation history within a session