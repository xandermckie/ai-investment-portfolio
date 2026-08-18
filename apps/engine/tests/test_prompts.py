from pathlib import Path

import yaml

PROMPTS = Path(__file__).resolve().parents[1] / "prompts"
REQUIRED = ("role", "context", "task", "output_format", "constraints", "examples")


def test_prompts_have_six_elements() -> None:
    files = list(PROMPTS.glob("*.yaml"))
    assert len(files) == 3
    for path in files:
        payload = yaml.safe_load(path.read_text(encoding="utf-8"))
        for key in REQUIRED:
            assert key in payload, f"{path.name} missing {key}"
            assert payload[key], f"{path.name} empty {key}"
