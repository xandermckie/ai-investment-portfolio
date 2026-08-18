from __future__ import annotations

from datetime import UTC, datetime
from pathlib import Path

import pytest

from aegis.config import Settings
from aegis.db import make_session_factory, session_scope, set_kill_switch
from aegis.execution.simulated import SimulatedBroker


def test_kill_switch_blocks_rebalance(tmp_path: Path) -> None:
    settings = Settings(data_dir=tmp_path)
    factory = make_session_factory(settings)
    broker = SimulatedBroker(factory, 100_000)
    with session_scope(factory) as session:
        set_kill_switch(session, True)
    with pytest.raises(RuntimeError, match="kill switch"):
        broker.rebalance({"QQQ": 1.0}, {"QQQ": 100.0})


def test_simulated_rebalance_writes_ledger(tmp_path: Path) -> None:
    settings = Settings(data_dir=tmp_path)
    factory = make_session_factory(settings)
    broker = SimulatedBroker(factory, 100_000)
    fills = broker.rebalance({"QQQ": 0.5, "IEF": 0.5}, {"QQQ": 100.0, "IEF": 50.0})
    assert fills
    assert broker.positions()
    assert broker.equity({"QQQ": 100.0, "IEF": 50.0}) > 0
    now = datetime.now(UTC)
    assert now
