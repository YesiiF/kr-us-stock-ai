"""Tests for engine.analysis.thesis — ThesisSynthesizer."""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from engine.analysis._base import InsufficientDataError
from engine.analysis.thesis import ThesisPick, ThesisSynthesizer


def _ticker_rows(ticker: str, closes: np.ndarray) -> list[dict[str, object]]:
    """Build canonical EOD rows for one ticker from a close-price path."""
    dates = pd.date_range(end="2026-05-19", periods=len(closes), freq="B")
    rows: list[dict[str, object]] = []
    for d, c in zip(dates, closes, strict=True):
        rows.append(
            {
                "date": d.date().isoformat(),
                "ticker": ticker,
                "name": f"{ticker} Corp",
                "market": "us",
                "open": float(c),
                "high": float(c) * 1.015,
                "low": float(c) * 0.985,
                "close": float(c),
                "volume": 1_000_000,
                "value": float(c) * 1_000_000,
                "market_cap": None,
                "shares_outstanding": None,
                "source_name": "fixture",
                "fetched_at": "2026-05-20T00:00:00+00:00",
            }
        )
    return rows


def _eod_frame(paths: dict[str, np.ndarray]) -> pd.DataFrame:
    rows: list[dict[str, object]] = []
    for ticker, closes in paths.items():
        rows.extend(_ticker_rows(ticker, closes))
    frame = pd.DataFrame(rows)
    frame["date"] = pd.to_datetime(frame["date"])
    return frame


_UP = np.linspace(100, 150, 40)
_DOWN = np.linspace(150, 100, 40)
_FLAT = np.full(40, 120.0)


# --------------------------------------------------------------------------
# Synthesis
# --------------------------------------------------------------------------


def test_synthesize_ranks_uptrend_above_downtrend() -> None:
    eod = _eod_frame({"UP": _UP, "DOWN": _DOWN, "FLAT": _FLAT})
    result = ThesisSynthesizer().synthesize(
        eod, market="us", universe=["UP", "DOWN", "FLAT"], top_n=1
    )
    assert len(result.picks) == 1
    assert result.picks[0].ticker == "UP"
    assert result.picks[0].direction == "BUY"


def test_synthesize_pick_has_stop_below_and_target_above_close() -> None:
    eod = _eod_frame({"UP": _UP, "DOWN": _DOWN})
    result = ThesisSynthesizer().synthesize(eod, market="us", universe=["UP", "DOWN"])
    pick = result.picks[0]
    assert pick.stop_loss < pick.last_close < pick.target_price
    assert pick.confidence >= 0.0


def test_synthesize_respects_top_n() -> None:
    eod = _eod_frame({"UP": _UP, "DOWN": _DOWN, "FLAT": _FLAT})
    result = ThesisSynthesizer().synthesize(
        eod, market="us", universe=["UP", "DOWN", "FLAT"], top_n=2
    )
    assert result.pick_count == 2
    assert result.universe_size == 3


def test_synthesize_skips_tickers_with_thin_history() -> None:
    eod = _eod_frame({"UP": _UP, "SHORT": np.linspace(100, 110, 15)})
    result = ThesisSynthesizer().synthesize(
        eod, market="us", universe=["UP", "SHORT"], top_n=5
    )
    assert {p.ticker for p in result.picks} == {"UP"}


def test_synthesize_skips_unknown_universe_tickers() -> None:
    eod = _eod_frame({"UP": _UP})
    result = ThesisSynthesizer().synthesize(
        eod, market="us", universe=["UP", "NOT_IN_DATA"], top_n=5
    )
    assert result.universe_size == 1


def test_synthesize_raises_when_no_ticker_scoreable() -> None:
    eod = _eod_frame({"SHORT": np.linspace(100, 110, 15)})
    with pytest.raises(InsufficientDataError, match="enough EOD history"):
        ThesisSynthesizer().synthesize(eod, market="us", universe=["SHORT"])


def test_synthesize_raises_on_empty_frame() -> None:
    with pytest.raises(InsufficientDataError, match="no rows"):
        ThesisSynthesizer().synthesize(pd.DataFrame(), market="us", universe=["X"])


def test_synthesize_fundamental_flag_lifts_score() -> None:
    eod = _eod_frame({"AAA": _FLAT.copy(), "BBB": _FLAT.copy()})
    funds = {"AAA": {"us-gaap:NetIncomeLoss": 100.0}, "BBB": {"us-gaap:NetIncomeLoss": -5.0}}
    result = ThesisSynthesizer().synthesize(
        eod, market="us", universe=["AAA", "BBB"], fundamentals=funds, top_n=1
    )
    # Identical price paths -> the positive-earnings ticker wins on fundamentals.
    assert result.picks[0].ticker == "AAA"


def test_synthesize_judge_fn_fills_consensus() -> None:
    eod = _eod_frame({"UP": _UP, "DOWN": _DOWN})

    def judge(_pick: ThesisPick) -> float:
        return 0.83

    result = ThesisSynthesizer().synthesize(
        eod, market="us", universe=["UP", "DOWN"], judge_fn=judge
    )
    assert all(p.judge_consensus == 0.83 for p in result.picks)


def test_synthesize_regime_changes_ordering_weights() -> None:
    # Crisis regime down-weights momentum; synthesis still produces picks.
    eod = _eod_frame({"UP": _UP, "DOWN": _DOWN, "FLAT": _FLAT})
    result = ThesisSynthesizer().synthesize(
        eod, market="us", universe=["UP", "DOWN", "FLAT"], regime="crisis", top_n=3
    )
    assert result.regime_ref == "crisis"
    assert result.pick_count == 3


# --------------------------------------------------------------------------
# run()
# --------------------------------------------------------------------------


def test_run_writes_thesis_yaml(tmp_path: Path) -> None:
    import yaml

    eod = _eod_frame({"UP": _UP, "DOWN": _DOWN})
    eod_path = tmp_path / "us-eod-2026-05-19.parquet"
    eod.to_parquet(eod_path, index=False, engine="pyarrow")
    out = ThesisSynthesizer().run(
        eod_path, tmp_path / "outputs", market="us", universe=["UP", "DOWN"], top_n=2
    )
    assert out.name == "thesis-us-2026-05-19.yaml"
    doc = yaml.safe_load(out.read_text(encoding="utf-8"))
    assert doc["market"] == "us"
    assert doc["pick_count"] == 2
    assert doc["picks"][0]["direction"] == "BUY"
