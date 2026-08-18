from __future__ import annotations

from typing import Any

from pydantic import ValidationError

from aegis.config import Settings
from aegis.llm.client import complete_json, load_prompt, render_system_prompt
from aegis.llm.schemas import EventIntelligence, PortfolioBrief, RiskGuardian


def analyze_events(settings: Settings, headlines: list[dict[str, Any]], regime: str) -> EventIntelligence | None:
    prompt = load_prompt(settings, "event_intelligence")
    user = (
        f"Current quantitative regime label: {regime}\n"
        f"Headlines JSON:\n{headlines[:12]}"
    )
    raw = complete_json(settings, render_system_prompt(prompt), user)
    return _parse(EventIntelligence, raw)


def write_brief(
    settings: Settings,
    portfolio: dict[str, Any],
    metrics: dict[str, Any] | None,
    regime: str,
) -> PortfolioBrief | None:
    prompt = load_prompt(settings, "portfolio_brief")
    user = (
        f"Regime: {regime}\n"
        f"Portfolio JSON:\n{portfolio}\n"
        f"Backtest metrics JSON:\n{metrics}"
    )
    raw = complete_json(settings, render_system_prompt(prompt), user)
    return _parse(PortfolioBrief, raw)


def review_risk(
    settings: Settings,
    portfolio: dict[str, Any],
    overlay: EventIntelligence | None,
    kill_switch: bool,
) -> RiskGuardian | None:
    prompt = load_prompt(settings, "risk_guardian")
    user = (
        f"Kill switch: {kill_switch}\n"
        f"Portfolio JSON:\n{portfolio}\n"
        f"Proposed overlay JSON:\n{None if overlay is None else overlay.model_dump()}"
    )
    raw = complete_json(settings, render_system_prompt(prompt), user)
    return _parse(RiskGuardian, raw)


def _parse(model: type, raw: dict[str, Any] | None):
    if raw is None:
        return None
    try:
        return model.model_validate(raw)
    except ValidationError:
        return None
