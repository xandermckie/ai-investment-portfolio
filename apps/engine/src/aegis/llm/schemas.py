from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field, field_validator

from aegis.constants import OVERLAY_TILT_CAP, UNIVERSE


class SectorTilt(BaseModel):
    symbol: str
    tilt: float = Field(ge=-OVERLAY_TILT_CAP, le=OVERLAY_TILT_CAP)

    @field_validator("symbol")
    @classmethod
    def allowlist(cls, value: str) -> str:
        ticker = value.upper().strip()
        if ticker not in UNIVERSE:
            raise ValueError(f"{ticker} is not in the investable universe")
        return ticker


class EventIntelligence(BaseModel):
    regime: Literal["risk_on", "risk_off", "mixed", "uncertain"]
    sector_tilts: list[SectorTilt] = Field(default_factory=list)
    confidence: float = Field(ge=0.0, le=1.0)
    what_would_falsify: str
    rationale: str

    def tilt_map(self) -> dict[str, float]:
        return {item.symbol: item.tilt for item in self.sector_tilts}


class PortfolioBrief(BaseModel):
    memo: str = Field(min_length=40, max_length=1600)


class RiskGuardian(BaseModel):
    allow_overlay: bool
    block_reason: str | None = None
    flags: list[str] = Field(default_factory=list)
    summary: str
