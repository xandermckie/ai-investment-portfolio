# Aegis Engine

Python research and paper-execution service.

```bash
cd apps/engine
uv sync --extra dev
uv run uvicorn aegis.main:app --reload --app-dir src --port 8000
uv run pytest
```
