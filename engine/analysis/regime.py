"""Market regime classifier (F-2 analysis layer).

Classifies trend / volatility / anomaly regime per market from macro
indicators, fully deterministically:

* Volatility — VIX level bands, falling back to realized-vol quantiles.
* Trend — a 20/60/200-day moving-average stack.
* Change point — a two-sided CUSUM on standardized returns.
* Anomaly — a robust z-score (median / MAD) of the latest feature.

The spec names ``IsolationForest`` for anomaly detection; a deterministic
robust-z detector is used instead because reproducibility is a hard
requirement for V0-V2 verification (a seeded forest would also work but
adds a heavy stochastic dependency). The detector is isolated in
:func:`_anomaly_score` so an ``IsolationForest`` adapter can replace it.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np
import pandas as pd  # type: ignore[import-untyped]

from engine.analysis._base import (
    InsufficientDataError,
    pivot_macro,
    read_macro_frame,
    write_yaml,
)

#: Per-market regime tags.
TREND_REGIMES = ("bull-trend", "bear-trend", "range", "crisis", "uncertain")
#: Global regime tags.
GLOBAL_REGIMES = ("risk-on", "risk-off", "transitional")
#: Minimum confidence to trust a per-market regime (spec: < 0.60 -> uncertain).
MIN_CONFIDENCE = 0.60


# --------------------------------------------------------------------------
# Configuration
# --------------------------------------------------------------------------


@dataclass(frozen=True)
class MarketSeries:
    """Series roles for one market.

    Attributes:
        equity_series: ``series_id`` of the market's equity index (for trend).
        vix_series: ``series_id`` of the market's volatility index, if any.
    """

    equity_series: str
    vix_series: str | None = None


@dataclass(frozen=True)
class RegimeConfig:
    """Maps market names to the macro series that describe them.

    The default wires US to FRED ``SP500`` / ``VIXCLS``; the KR equity
    series id is operator-supplied (FRED carries no KOSPI). Markets whose
    series are absent from the data are classified ``uncertain``.
    """

    markets: Mapping[str, MarketSeries] = field(
        default_factory=lambda: {
            "us": MarketSeries(equity_series="SP500", vix_series="VIXCLS"),
            "kr": MarketSeries(equity_series="KOSPI", vix_series=None),
        }
    )
    global_vix_series: str = "VIXCLS"


# --------------------------------------------------------------------------
# Results
# --------------------------------------------------------------------------


@dataclass
class MarketRegime:
    """The classified regime for a single market."""

    market: str
    regime: str
    confidence: float
    trend: str
    volatility: str
    regime_shift: bool
    anomaly_score: float


@dataclass
class RegimeResult:
    """The full regime classification across markets."""

    date: str
    markets: dict[str, MarketRegime]
    global_regime: str
    vix_level: float | None
    confidence: float
    notes: str

    def to_document(self) -> dict[str, object]:
        """Render the spec ``regime-{date}.yaml`` document."""
        doc: dict[str, object] = {
            "date": self.date,
            "global_regime": self.global_regime,
            "vix_level": self.vix_level,
            "confidence": round(self.confidence, 4),
            "notes": self.notes,
        }
        for name, mr in self.markets.items():
            doc[f"{name}_regime"] = mr.regime
        doc["markets"] = {
            name: {
                "regime": mr.regime,
                "confidence": round(mr.confidence, 4),
                "trend": mr.trend,
                "volatility": mr.volatility,
                "regime_shift": mr.regime_shift,
                "anomaly_score": round(mr.anomaly_score, 4),
            }
            for name, mr in self.markets.items()
        }
        return doc


# --------------------------------------------------------------------------
# Deterministic primitives
# --------------------------------------------------------------------------


def cusum_change_point(returns: pd.Series, *, threshold: float = 5.0) -> int | None:
    """Return the index of a CUSUM change point, or ``None`` if none.

    Two-sided CUSUM on standardized returns with a 0.5-sigma slack.
    """
    values = returns.dropna().to_numpy(dtype=float)
    if len(values) < 10:
        return None
    mean = float(values.mean())
    std = float(values.std(ddof=1))
    # A series with negligible variance has no detectable change point;
    # the floor sits far below any real daily-return std (~1e-3..1e-1).
    if std < 1e-12:
        return None
    standardized = (values - mean) / std
    s_pos = 0.0
    s_neg = 0.0
    for i, z in enumerate(standardized):
        s_pos = max(0.0, s_pos + z - 0.5)
        s_neg = min(0.0, s_neg + z + 0.5)
        if s_pos > threshold or s_neg < -threshold:
            return i
    return None


def _anomaly_score(window: np.ndarray, latest: float) -> float:
    """Robust z-score (median / MAD) of ``latest`` against ``window``."""
    if len(window) < 3:
        return 0.0
    median = float(np.median(window))
    mad = float(np.median(np.abs(window - median)))
    if mad == 0.0:
        return 0.0
    return abs(latest - median) / (1.4826 * mad)


def _trend_regime(prices: pd.Series) -> tuple[str, float]:
    """Classify trend from a 20/60/200-day MA stack.

    Returns ``(trend, agreement)`` where agreement in [0, 1] reflects how
    cleanly the moving averages stack.
    """
    series = prices.dropna()
    if len(series) < 20:
        return "uncertain", 0.0
    last = float(series.iloc[-1])
    ma20 = float(series.tail(20).mean())
    ma60 = float(series.tail(60).mean()) if len(series) >= 60 else None
    ma200 = float(series.tail(200).mean()) if len(series) >= 200 else None
    longs = [m for m in (ma60, ma200) if m is not None]
    bullish = last > ma20 and all(ma20 > m for m in longs)
    bearish = last < ma20 and all(ma20 < m for m in longs)
    if bullish:
        return "bull-trend", 1.0 if ma200 is not None else 0.85
    if bearish:
        return "bear-trend", 1.0 if ma200 is not None else 0.85
    return "range", 0.7


def _volatility_regime(
    vix: pd.Series | None, returns: pd.Series
) -> tuple[str, float | None]:
    """Classify volatility from a VIX series, falling back to realized vol."""
    if vix is not None:
        clean = vix.dropna()
        if len(clean):
            level = float(clean.iloc[-1])
            if level >= 35:
                return "crisis", level
            if level >= 25:
                return "elevated", level
            if level >= 15:
                return "normal", level
            return "low", level
    realized = returns.dropna()
    if len(realized) < 20:
        return "normal", None
    daily_std = float(realized.tail(20).std())
    # Annualize (sqrt of trading days) and band on absolute levels — robust
    # where a quantile rank would degenerate on near-constant series.
    annualized = daily_std * (252.0**0.5)
    if annualized >= 0.40:
        return "crisis", None
    if annualized >= 0.25:
        return "elevated", None
    if annualized <= 0.10:
        return "low", None
    return "normal", None


# --------------------------------------------------------------------------
# Classifier
# --------------------------------------------------------------------------


class RegimeClassifier:
    """Classifies market regimes from a wide macro frame."""

    def __init__(self, config: RegimeConfig | None = None) -> None:
        self.config = config or RegimeConfig()

    def classify(self, macro_wide: pd.DataFrame, *, window_days: int = 60) -> RegimeResult:
        """Classify every configured market from a wide macro frame.

        Args:
            macro_wide: Date-indexed frame with one column per ``series_id``
                (see :func:`engine.analysis._base.pivot_macro`).
            window_days: Look-back window for volatility/anomaly features.

        Raises:
            InsufficientDataError: If the frame has no rows.
        """
        if macro_wide.empty:
            raise InsufficientDataError("macro frame has no rows")
        as_of = macro_wide.index.max()
        date_str = pd.Timestamp(as_of).date().isoformat()

        markets: dict[str, MarketRegime] = {}
        for name, roles in self.config.markets.items():
            markets[name] = self._classify_market(name, roles, macro_wide, window_days)

        vix_level = self._global_vix(macro_wide)
        confidences = [m.confidence for m in markets.values() if m.regime != "uncertain"]
        overall = min(confidences) if confidences else 0.0
        global_regime = self._global_regime(markets, vix_level)
        notes = self._notes(markets, vix_level)
        return RegimeResult(
            date=date_str,
            markets=markets,
            global_regime=global_regime,
            vix_level=vix_level,
            confidence=overall,
            notes=notes,
        )

    def run(
        self,
        macro_path: Path,
        output_dir: Path,
        *,
        window_days: int = 60,
    ) -> Path:
        """Read a macro Parquet artifact and write ``regime-{date}.yaml``.

        Returns:
            The path of the written regime YAML.
        """
        frame = read_macro_frame(macro_path)
        result = self.classify(pivot_macro(frame), window_days=window_days)
        return write_yaml(result.to_document(), output_dir / f"regime-{result.date}.yaml")

    # ------------------------------------------------------------ internals

    def _classify_market(
        self,
        name: str,
        roles: MarketSeries,
        macro_wide: pd.DataFrame,
        window_days: int,
    ) -> MarketRegime:
        """Classify one market; missing series yield an ``uncertain`` regime."""
        if roles.equity_series not in macro_wide.columns:
            return MarketRegime(name, "uncertain", 0.0, "uncertain", "normal", False, 0.0)
        prices = macro_wide[roles.equity_series].dropna()
        if len(prices) < 20:
            return MarketRegime(name, "uncertain", 0.0, "uncertain", "normal", False, 0.0)

        returns = prices.pct_change().dropna()
        trend, agreement = _trend_regime(prices)
        vix_series = (
            macro_wide[roles.vix_series]
            if roles.vix_series and roles.vix_series in macro_wide.columns
            else None
        )
        volatility, _ = _volatility_regime(vix_series, returns)

        change_point = cusum_change_point(returns.tail(window_days))
        regime_shift = change_point is not None

        window = returns.tail(window_days).to_numpy(dtype=float)
        latest = float(returns.iloc[-1]) if len(returns) else 0.0
        anomaly = _anomaly_score(window, latest)

        data_conf = min(1.0, len(prices) / 200.0)
        confidence = round(data_conf * agreement, 4)
        regime = "crisis" if volatility == "crisis" else trend
        if volatility == "crisis":
            confidence = max(confidence, 0.80)
        if confidence < MIN_CONFIDENCE or regime == "uncertain":
            regime = "uncertain"
        return MarketRegime(
            market=name,
            regime=regime,
            confidence=confidence,
            trend=trend,
            volatility=volatility,
            regime_shift=regime_shift,
            anomaly_score=anomaly,
        )

    def _global_vix(self, macro_wide: pd.DataFrame) -> float | None:
        """Return the latest global VIX level, if the series is present."""
        series_id = self.config.global_vix_series
        if series_id not in macro_wide.columns:
            return None
        clean = macro_wide[series_id].dropna()
        return float(clean.iloc[-1]) if len(clean) else None

    @staticmethod
    def _global_regime(
        markets: Mapping[str, MarketRegime], vix_level: float | None
    ) -> str:
        """Aggregate per-market regimes into a global risk posture."""
        regimes = [m.regime for m in markets.values() if m.regime != "uncertain"]
        if not regimes:
            return "transitional"
        if any(r == "crisis" for r in regimes) or (vix_level is not None and vix_level >= 30):
            return "risk-off"
        if all(r == "bull-trend" for r in regimes) and (
            vix_level is None or vix_level < 20
        ):
            return "risk-on"
        if all(r == "bear-trend" for r in regimes):
            return "risk-off"
        return "transitional"

    @staticmethod
    def _notes(markets: Mapping[str, MarketRegime], vix_level: float | None) -> str:
        """Build a human-readable summary line."""
        parts: list[str] = []
        if vix_level is not None:
            parts.append(f"VIX {vix_level:.1f}")
        for name, mr in markets.items():
            tag = f"{name}={mr.regime}"
            if mr.regime_shift:
                tag += " (shift detected)"
            parts.append(tag)
        return ", ".join(parts) if parts else "no classifiable markets"
