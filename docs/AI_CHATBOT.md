# Hybrid AI Chatbot — Phase 1

## Scope
Phase 1 adds a Python-standard-library CLI, provider routing, non-secret configuration, and an execution-policy classifier. It does not install model weights, start a local inference server, execute AI-generated commands, or persist conversation history.

## Requirements
- Python 3.11+ (uses the standard-library `tomllib`).
- For local inference: a running llama.cpp server exposing an OpenAI-compatible `/v1/chat/completions` endpoint.
- For cloud inference: an OpenAI API key and/or Gemini API key, plus a configured model name.

## Install/configure
From the repository root:

    python -m opencli init

This creates `~/.config/open-cli/ai.toml` with restrictive permissions. It refuses to overwrite an existing file. API keys are never written to this file.

Configure model names in `ai.toml`. The local default endpoint is `http://127.0.0.1:8080/v1`.

Set cloud credentials in the current Termux shell (do not paste keys into chat or commit them):

    export OPENAI_API_KEY='...'
    export GEMINI_API_KEY='...'

For persistent use, store credentials in a user-private shell environment file outside the repository, with mode 600. Do not put secrets in Git-tracked files.

## Usage

    python -m opencli status
    python -m opencli chat --provider local
    python -m opencli chat --provider openai
    python -m opencli chat --provider gemini

Provider selection is explicit. There is no automatic fallback to cloud, preventing unexpected API charges or disclosure of local prompts. Conversation history exists only in process memory and is discarded on exit. Use `/clear` to clear the current context and `/exit` to quit.

## Execution policy

Phase 1 only classifies proposed actions; it does not execute them. Read-only Git inspection is eligible for no-approval classification. Mutating Git operations require approval. Force/destructive flags, credential paths, shell evaluation, and unknown executables are blocked. A later execution phase must use argv arrays with `shell=False`, strict path scoping, explicit confirmation for mutations, and audit logging.

## Provider behavior
- Local: llama.cpp OpenAI-compatible chat completions endpoint.
- OpenAI: Responses API; key read from `OPENAI_API_KEY`.
- Gemini: `generateContent`; key read from `GEMINI_API_KEY`.

Network/API behavior must be verified with user-supplied valid credentials and a reachable model endpoint. No keys are included in tests.

## Tests

    PYTHONPATH=. python -m unittest discover -s tests -p 'test_ai_*.py' -v

No third-party Python packages are required for Phase 1.
