"""Tests for engine.analysis.sizing — RiskSizer + caps."""

from __future__ import annotations

from pathlib import Path

import pytest
import yaml

from engine.analysis._base import AnalysisError
from engine.analysis.sizing import (
    RiskSizer,
    SizingConfig,
    SizingInput,
    from_thesis,
)
from engine.analysis.thesis import ThesisPick, ThesisResult


def _inp(
    ticker: str,
    *,
    entry: float = 100.0,
    stop: float = 90.0,
    target: float = 130.0,
    conf: float = 0.7,
    sector: str | None = None,
) -> SizingInput:
    return SizingInput(
        ticker=ticker,
        name=f"{ticker} Corp",
        entry=entry,
        stop=stop,
        target=target,
        confidence=conf,
        sector=sector,
    )


# --------------------------------------------------------------------------
# Sizing methods
# --------------------------------------------------------------------------


def test_fixed_fractional_sizes_by_risk_budget() -> None:
    result = RiskSizer().size(
        [_inp("AAA")], market="us", date="2026-05-19", capital=100_000
    )
    # risk_pct 0.01 -> budget 1000, risk/share 10 -> 100 shares.
    assert result.orders[0].quantity == 100
    assert result.sizing_method == "fixed_fractional"


def test_kelly_method_sizes_and_bounds_at_25_pct() -> None:
    sizer = RiskSizer(SizingConfig(method="kelly"))
    result = sizer.size(
        [_inp("AAA", conf=0.95)], market="us", date="2026-05-19", capital=100_000
    )
    order = result.orders[0]
    assert order.quantity > 0
    assert order.position_value <= 100_000 * 0.25 + 1e-6


def test_vol_target_splits_budget_across_picks() -> None:
    sizer = RiskSizer(SizingConfig(method="vol_target"))
    result = sizer.size(
        [_inp("AAA"), _inp("BBB")], market="us", date="2026-05-19", capital=100_000
    )
    assert len(result.orders) == 2
    assert result.sizing_method == "vol_target"


def test_unknown_sizing_method_rejected() -> None:
    with pytest.raises(ValueError, match="unknown sizing method"):
        SizingConfig(method="moon-math")


# --------------------------------------------------------------------------
# Caps
# --------------------------------------------------------------------------


def test_capital_must_be_positive() -> None:
    with pytest.raises(AnalysisError, match="capital must be positive"):
        RiskSizer().size([_inp("AAA")], market="us", date="2026-05-19", capital=0)


def test_concentration_cap_reduces_position() -> None:
    result = RiskSizer().size(
        [_inp("AAA")],
        market="us",
        date="2026-05-19",
        capital=100_000,
        concentration_cap_pct=0.05,
    )
    order = result.orders[0]
    assert order.position_value <= 100_000 * 0.05 + 1e-6
    assert any("concentration" in n for n in order.notes)


def test_daily_loss_cap_drops_orders_past_budget() -> None:
    # 3 picks each risking 1000 worst-case; -2% of 100k = 2000 budget.
    picks = [_inp(t) for t in ("AAA", "BBB", "CCC")]
    result = RiskSizer().size(
        picks, market="us", date="2026-05-19", capital=100_000, daily_loss_cap_pct=-2.0
    )
    assert len(result.orders) == 2
    assert any("daily-loss" in d["reason"] for d in result.dropped)
    assert all(o.daily_loss_remaining_after >= -1e-9 for o in result.orders)


def test_sector_cap_drops_marginal_pick() -> None:
    # Each tech position is ~20k; two of them breach the 30k sector cap.
    a = _inp("AAA", entry=100, stop=95, conf=0.9, sector="tech")
    b = _inp("BBB", entry=100, stop=95, conf=0.8, sector="tech")
    result = RiskSizer().size(
        [a, b], market="us", date="2026-05-19", capital=100_000
    )
    assert [o.ticker for o in result.orders] == ["AAA"]
    assert any("sector" in d["reason"] for d in result.dropped)


def test_invalid_entry_stop_is_dropped() -> None:
    bad = _inp("BAD", entry=100, stop=110)  # stop above entry
    result = RiskSizer().size([bad], market="us", date="2026-05-19", capital=100_000)
    assert result.orders == []
    assert result.dropped[0]["reason"] == "invalid entry/stop"


def test_every_order_is_hitl_required() -> None:
    result = RiskSizer().size(
        [_inp("AAA")], market="us", date="2026-05-19", capital=100_000, br=3
    )
    assert result.orders[0].hitl_required is True
    assert result.to_document()["hitl_required"] is True


def test_estimated_pnl_impact_is_negative_loss() -> None:
    result = RiskSizer().size(
        [_inp("AAA")], market="us", date="2026-05-19", capital=100_000
    )
    assert result.orders[0].estimated_pnl_impact < 0


# --------------------------------------------------------------------------
# from_thesis + run
# --------------------------------------------------------------------------


def _thesis_result() -> ThesisResult:
    pick = ThesisPick(
        ticker="AAA",
        name="AAA Corp",
        direction="BUY",
        score=0.8,
        confidence=0.8,
        last_close=100.0,
        target_price=130.0,
        stop_loss=90.0,
        horizon_days=14,
        rationale="strong",
    )
    return ThesisResult(
        date="2026-05-19", market="us", regime_ref="bull-trend", picks=[pick], universe_size=1
    )


def test_from_thesis_converts_buy_picks() -> None:
    inputs = from_thesis(_thesis_result(), sectors={"AAA": "tech"})
    assert len(inputs) == 1
    assert inputs[0].entry == 100.0
    assert inputs[0].sector == "tech"


def test_run_writes_orders_yaml(tmp_path: Path) -> None:
    thesis_doc = {
        "market": "us",
        "date": "2026-05-19",
        "picks": [
            {
                "ticker": "AAA",
                "name": "AAA Corp",
                "direction": "BUY",
                "last_close": 100.0,
                "stop_loss": 90.0,
                "target_price": 130.0,
                "confidence": 0.7,
            }
        ],
    }
    thesis_path = tmp_path / "thesis-us-2026-05-19.yaml"
    thesis_path.write_text(yaml.safe_dump(thesis_doc), encoding="utf-8")
    out = RiskSizer().run(thesis_path, tmp_path / "outputs", capital=100_000)
    assert out.name == "orders-us-2026-05-19.yaml"
    doc = yaml.safe_load(out.read_text(encoding="utf-8"))
    assert doc["order_count"] == 1
    assert doc["orders"][0]["hitl_required"] is True
    assert doc["total_risk_pct"] > 0
