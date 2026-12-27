# Chainlit chatbot

A Chainlit assistant that sends the current conversation to Gemini through LiteLLM. Conversation history stays in the current session and is cleared on chat end. The app does not write a shared transcript.

[![CI](https://github.com/Sohail-AI-Architect/chainlit_chatbot/actions/workflows/ci.yml/badge.svg)](https://github.com/Sohail-AI-Architect/chainlit_chatbot/actions/workflows/ci.yml) ![Python](https://img.shields.io/badge/Python-155e75) ![Chainlit](https://img.shields.io/badge/Chainlit-155e75)

## What to try

Compare a follow-up message in the same conversation with a new session. Only use text you are comfortable sharing with the provider.

[Inspect CI runs](https://github.com/Sohail-AI-Architect/chainlit_chatbot/actions)

## Local configuration

Set `GEMINI_API_KEY` in the server environment. For development, copy
`.env.example` to `.env` from the repository root and fill in the local
copy only. A process environment variable takes precedence. Keep the tracked
template empty and use a separate key for each deployment.

The default browser origins are `http://localhost:8000` and `http://127.0.0.1:8000`. For another host, add its exact origin to `allow_origins` in `.chainlit/config.toml` and restart Chainlit.

## Offline checks

Run these commands at the repository root in a fresh Python 3.12 environment on Linux.
The dependency install uses the package index. Tests use fake provider responses
and require no API key.

```bash
python scripts/check_hygiene.py
python -m pip install --require-hashes --only-binary=:all: -r requirements-dev.txt
python -m ruff check app.py scripts tests
python -m pytest -q --disable-socket --allow-unix-socket
```

The hygiene check reads the Git index. Stage the intended files before running it.
If a key has ever been public, revoke it at the provider and review its usage.
