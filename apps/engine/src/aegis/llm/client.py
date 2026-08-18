from __future__ import annotations

import json
from typing import Any

import httpx
import yaml

from aegis.config import Settings


def load_prompt(settings: Settings, name: str) -> dict[str, Any]:
    path = settings.prompts_dir / f"{name}.yaml"
    with path.open(encoding="utf-8") as handle:
        payload = yaml.safe_load(handle)
    if not isinstance(payload, dict):
        raise ValueError(f"prompt {name} is not a mapping")
    return payload


def render_system_prompt(prompt: dict[str, Any]) -> str:
    examples = prompt.get("examples") or []
    example_text = ""
    if examples:
        chunks = []
        for item in examples:
            chunks.append(f"Input:\n{item.get('input', '')}\nOutput:\n{item.get('output', '')}")
        example_text = "\n\n".join(chunks)
    return (
        f"Role:\n{prompt.get('role', '').strip()}\n\n"
        f"Context:\n{prompt.get('context', '').strip()}\n\n"
        f"Task:\n{prompt.get('task', '').strip()}\n\n"
        f"Output format:\n{prompt.get('output_format', '').strip()}\n\n"
        f"Constraints:\n{prompt.get('constraints', '').strip()}\n\n"
        f"Examples:\n{example_text}".strip()
    )


def complete_json(settings: Settings, system_prompt: str, user_prompt: str) -> dict[str, Any] | None:
    if not settings.has_llm:
        return None
    body = {
        "model": settings.openai_model,
        "temperature": 0.2,
        "response_format": {"type": "json_object"},
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
    }
    url = settings.openai_base_url.rstrip("/") + "/chat/completions"
    headers = {
        "Authorization": f"Bearer {settings.openai_api_key}",
        "Content-Type": "application/json",
    }
    try:
        response = httpx.post(url, headers=headers, json=body, timeout=45.0)
        response.raise_for_status()
        payload = response.json()
        content = payload["choices"][0]["message"]["content"]
        parsed = json.loads(content)
    except (httpx.HTTPError, KeyError, IndexError, json.JSONDecodeError, TypeError):
        return None
    if not isinstance(parsed, dict):
        return None
    return parsed
