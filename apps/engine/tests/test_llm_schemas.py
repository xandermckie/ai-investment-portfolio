from __future__ import annotations

import pytest
from pydantic import ValidationError

from aegis.llm.schemas import EventIntelligence, RiskGuardian


def test_event_intelligence_rejects_unknown_ticker() -> None:
    with pytest.raises(ValidationError):
        EventIntelligence.model_validate(
            {
                "regime": "risk_on",
                "sector_tilts": [{"symbol": "NVDA", "tilt": 0.05}],
                "confidence": 0.8,
                "what_would_falsify": "Price mean-reverts.",
                "rationale": "Single-name lottery is not allowed.",
            }
        )


def test_event_intelligence_caps_tilt() -> None:
    with pytest.raises(ValidationError):
        EventIntelligence.model_validate(
            {
                "regime": "mixed",
                "sector_tilts": [{"symbol": "XLE", "tilt": 0.5}],
                "confidence": 0.9,
                "what_would_falsify": "Oil reverses.",
                "rationale": "Tilt too large.",
            }
        )


def test_valid_overlay_parses() -> None:
    model = EventIntelligence.model_validate(
        {
            "regime": "mixed",
            "sector_tilts": [{"symbol": "xle", "tilt": 0.08}],
            "confidence": 0.62,
            "what_would_falsify": "Oil gives back the spike.",
            "rationale": "Supply shock supports energy.",
        }
    )
    assert model.tilt_map() == {"XLE": 0.08}


def test_guardian_schema() -> None:
    model = RiskGuardian.model_validate(
        {
            "allow_overlay": False,
            "block_reason": "cluster cap",
            "flags": ["cluster_concentration"],
            "summary": "Block stacked tech exposure.",
        }
    )
    assert model.allow_overlay is False
