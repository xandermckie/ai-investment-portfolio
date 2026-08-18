from __future__ import annotations

import asyncio
import json
from collections.abc import AsyncIterator
from typing import Literal

from fastapi import APIRouter, HTTPException, Query
from fastapi.responses import StreamingResponse

from aegis.api.schemas import (
    BacktestOut,
    BriefOut,
    EventOut,
    HealthOut,
    IngestOut,
    KillSwitchIn,
    MacroOut,
    MetricsOut,
    PortfolioOut,
    ProjectOut,
    QuotesSnapshotOut,
    TradeOut,
)
from aegis.constants import DISCLAIMER
from aegis.services import ResearchDesk

router = APIRouter()
desk: ResearchDesk | None = None


def bind_desk(instance: ResearchDesk) -> None:
    global desk
    desk = instance


def _desk() -> ResearchDesk:
    if desk is None:
        raise HTTPException(status_code=503, detail="research desk is not ready")
    return desk


@router.get("/health", response_model=HealthOut)
def health() -> HealthOut:
    return HealthOut.model_validate(_desk().health())


@router.post("/ingest", response_model=IngestOut)
def ingest() -> IngestOut:
    try:
        result = _desk().ingest()
    except Exception as exc:  # noqa: BLE001 - surface ingest failures to the operator
        raise HTTPException(status_code=502, detail=str(exc)) from exc
    return IngestOut.model_validate(result)


@router.get("/portfolio", response_model=PortfolioOut)
def portfolio() -> PortfolioOut:
    try:
        built = _desk().portfolio()
    except ValueError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    return PortfolioOut.model_validate(built)


@router.get("/backtest", response_model=BacktestOut)
def backtest() -> BacktestOut:
    try:
        result = _desk().backtest()
    except ValueError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    return BacktestOut.model_validate(result)


@router.get("/metrics", response_model=MetricsOut)
def metrics() -> MetricsOut:
    try:
        result = _desk().metrics()
    except ValueError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    return MetricsOut.model_validate(result)


@router.get("/events", response_model=list[EventOut])
def events() -> list[EventOut]:
    return [EventOut.model_validate(item) for item in _desk().events()]


@router.get("/research", response_model=BriefOut)
def research() -> BriefOut:
    try:
        return BriefOut.model_validate(_desk().brief())
    except ValueError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc


@router.get("/trades", response_model=list[TradeOut])
def trades() -> list[TradeOut]:
    return [TradeOut.model_validate(item) for item in _desk().trades()]


@router.get("/quotes", response_model=QuotesSnapshotOut)
def quotes() -> QuotesSnapshotOut:
    return QuotesSnapshotOut.model_validate(_desk().quotes())


@router.get("/quotes/stream")
async def quotes_stream() -> StreamingResponse:
    async def generate() -> AsyncIterator[str]:
        while True:
            payload = _desk().quotes()
            yield f"data: {json.dumps(payload, default=str)}\n\n"
            await asyncio.sleep(1)

    return StreamingResponse(
        generate(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        },
    )


@router.get("/macro", response_model=MacroOut)
def macro() -> MacroOut:
    return MacroOut.model_validate(_desk().macro())


@router.get("/project", response_model=ProjectOut)
def project(
    principal: float = Query(default=10000, ge=0),
    contribution: float = Query(default=500, ge=0),
    frequency: Literal["weekly", "monthly", "yearly"] = "monthly",
    years: int = Query(default=10, ge=1, le=40),
) -> ProjectOut:
    try:
        result = _desk().project(principal, contribution, frequency, years)
    except ValueError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    return ProjectOut.model_validate(result)


@router.post("/rebalance")
def rebalance() -> dict:
    try:
        return _desk().rebalance()
    except RuntimeError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc


@router.post("/kill-switch")
def kill_switch(body: KillSwitchIn) -> dict:
    enabled = _desk().set_kill_switch(body.enabled)
    return {"kill_switch": enabled, "disclaimer": DISCLAIMER}
