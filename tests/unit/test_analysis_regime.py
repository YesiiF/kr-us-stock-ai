"""Tests for engine.analysis.regime — RegimeClassifier + primitives."""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from engine.analysis._base import InsufficientDataError
from engine.analysis.regime import (
    MarketSeries,
    RegimeClassifier,
    RegimeConfig,
    cusum_change_point,
)


def _wide(equity: np.ndarray, vix: np.ndarray | None = None) -> pd.DataFrame:
    """Build a wide macro frame (date index x series_id columns)."""
    idx = pd.date_range("2025-01-01", periods=len(equity), freq="B")
    data: dict[str, np.ndarray] = {"SP500": equity}
    if vix is not None:
        data["VIXCLS"] = vix
    return pd.DataFrame(data, index=idx)


# --------------------------------------------------------------------------
# CUSUM
# --------------------------------------------------------------------------


def test_cusum_detects_level_shift() -> None:
    # Two regimes with different means -> a change point exists; CUSUM flags
    # the first sustained deviation from the global mean.
    stable = cusum_change_point(pd.Series([0.001] * 120))
    shifted = cusum_change_point(pd.Series([0.001] * 60 + [0.05] * 60))
    assert stable is None
    assert shifted is not None


def test_cusum_returns_none_for_stable_series() -> None:
    assert cusum_change_point(pd.Series([0.001] * 100)) is None


def test_cusum_returns_none_for_short_series() -> None:
    assert cusum_change_point(pd.Series([0.01, 0.02, 0.03])) is None


# --------------------------------------------------------------------------
# Trend regimes
# --------------------------------------------------------------------------


def test_classify_bull_trend() -> None:
    result = RegimeClassifier().classify(
        _wide(np.linspace(100, 200, 250), vix=np.full(250, 15.0))
    )
    assert result.markets["us"].regime == "bull-trend"
    assert result.markets["us"].confidence >= 0.60
    assert result.global_regime == "risk-on"


def test_classify_bear_trend() -> None:
    result = RegimeClassifier().classify(
        _wide(np.linspace(200, 100, 250), vix=np.full(250, 22.0))
    )
    assert result.markets["us"].regime == "bear-trend"
    assert result.global_regime == "risk-off"


def test_classify_crisis_overrides_trend() -> None:
    # Rising prices, but a VIX spike forces the crisis regime.
    vix = np.full(250, 16.0)
    vix[-1] = 42.0
    result = RegimeClassifier().classify(_wide(np.linspace(100, 200, 250), vix=vix))
    assert result.markets["us"].regime == "crisis"
    assert result.global_regime == "risk-off"
    assert result.vix_level == 42.0


def test_classify_range_for_oscillating_series() -> None:
    oscillating = 150 + 10 * np.sin(np.linspace(0, 12 * np.pi, 250))
    result = RegimeClassifier().classify(_wide(oscillating, vix=np.full(250, 17.0)))
    assert result.markets["us"].regime in {"range", "uncertain"}


def test_missing_equity_series_yields_uncertain() -> None:
    # KR has no KOSPI column -> uncertain, contributes no confidence.
    result = RegimeClassifier().classify(
        _wide(np.linspace(100, 200, 250), vix=np.full(250, 15.0))
    )
    assert result.markets["kr"].regime == "uncertain"


def test_low_confidence_forces_uncertain() -> None:
    # Only 100 points -> data_conf 0.5 -> confidence < 0.60 -> uncertain.
    result = RegimeClassifier().classify(
        _wide(np.linspace(100, 200, 100), vix=np.full(100, 15.0))
    )
    assert result.markets["us"].confidence < 0.60
    assert result.markets["us"].regime == "uncertain"


def test_global_regime_transitional_when_markets_diverge() -> None:
    idx = pd.date_range("2025-01-01", periods=250, freq="B")
    wide = pd.DataFrame(
        {
            "SP500": np.linspace(100, 200, 250),
            "KOSPI": np.linspace(200, 100, 250),
            "VIXCLS": np.full(250, 18.0),
        },
        index=idx,
    )
    config = RegimeConfig()  # default markets us=SP500, kr=KOSPI
    result = RegimeClassifier(config).classify(wide)
    assert result.markets["us"].regime == "bull-trend"
    assert result.markets["kr"].regime == "bear-trend"
    assert result.global_regime == "transitional"


# --------------------------------------------------------------------------
# Volatility bands
# --------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("vix", "expected"),
    [(12.0, "low"), (18.0, "normal"), (28.0, "elevated"), (42.0, "crisis")],
)
def test_volatility_bands_from_vix_level(vix: float, expected: str) -> None:
    result = RegimeClassifier().classify(
        _wide(np.linspace(100, 200, 250), vix=np.full(250, vix))
    )
    assert result.markets["us"].volatility == expected


def test_realized_vol_fallback_when_no_vix_series() -> None:
    # us configured without a VIX series -> volatility from realized returns.
    config = RegimeConfig(markets={"us": MarketSeries(equity_series="SP500")})
    calm = RegimeClassifier(config).classify(_wide(np.linspace(100, 200, 250)))
    assert calm.markets["us"].volatility == "low"

    rng = np.random.default_rng(42)
    noisy = 150 + np.cumsum(rng.normal(0, 6.0, 250))
    wild = RegimeClassifier(config).classify(_wide(np.abs(noisy) + 50))
    assert wild.markets["us"].volatility in {"elevated", "crisis", "normal"}


def test_global_vix_absent_yields_none_level() -> None:
    config = RegimeConfig(
        markets={"us": MarketSeries(equity_series="SP500")},
        global_vix_series="NOT_PRESENT",
    )
    result = RegimeClassifier(config).classify(_wide(np.linspace(100, 200, 250)))
    assert result.vix_level is None


# --------------------------------------------------------------------------
# run() + errors
# --------------------------------------------------------------------------


def test_classify_rejects_empty_frame() -> None:
    with pytest.raises(InsufficientDataError, match="no rows"):
        RegimeClassifier().classify(pd.DataFrame())


def test_run_writes_regime_yaml(tmp_path: Path) -> None:
    import yaml

    rows: list[dict[str, object]] = []
    dates = pd.date_range("2025-01-01", periods=250, freq="B")
    equity = np.linspace(100, 200, 250)
    for d, v in zip(dates, equity, strict=True):
        rows.append({"date": d.date().isoformat(), "series_id": "SP500", "value": float(v)})
        rows.append({"date": d.date().isoformat(), "series_id": "VIXCLS", "value": 15.0})
    macro_path = tmp_path / "macro.parquet"
    pd.DataFrame(rows).to_parquet(macro_path, index=False, engine="pyarrow")

    out = RegimeClassifier().run(macro_path, tmp_path / "outputs")
    assert out.name.startswith("regime-")
    doc = yaml.safe_load(out.read_text(encoding="utf-8"))
    assert doc["us_regime"] == "bull-trend"
    assert doc["global_regime"] == "risk-on"
    assert "markets" in doc
    assert doc["markets"]["us"]["trend"] == "bull-trend"
