from aegis.backtest.metrics import future_value, project_contributions


def test_zero_rate_monthly_contributions() -> None:
    result = project_contributions(1000, 100, "monthly", 1, 0.0, 0.0)
    assert abs(result["strategy_end"] - 2200.0) < 1e-9
    assert abs(result["contributed"] - 2200.0) < 1e-9
    assert result["series"][0]["strategy"] == 1000.0


def test_lump_sum_compounds_at_cagr() -> None:
    result = project_contributions(1000, 0, "yearly", 1, 0.10, 0.05)
    assert abs(result["strategy_end"] - 1100.0) < 1e-9
    assert abs(result["spy_end"] - 1050.0) < 1e-9
    assert abs(future_value(1000, 0, 1, 2, 0.10) - 1210.0) < 1e-9
