"""Thesis synthesizer (F-2 analysis layer).

Turns EOD price history, optional fundamentals, and a regime tag into a
ranked set of long-side thesis picks — *deterministically*. Features
(momentum, MA-stack trend, relative strength, realized volatility, a
fundamental flag) are percentile-ranked across the universe and combined
with regime-dependent weights. Identical inputs always yield identical
``thesis-{market}-{date}.yaml`` output.

LLM judgement is **not** part of synthesis (spec: "never apply self-refine
on trading decisions"). It enters only through the optional ``judge_fn``
seam, which the V4 multi-judge gate supplies; absent it, ``judge_consensus``
is left ``None`` for a downstream judge to fill.
"""

from __future__ import annotations

from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass, field
from pathlib import Path

import pandas as pd  # type: ignore[import-untyped]

from engine.analysis._base import (
    InsufficientDataError,
    read_eod_frame,
    write_yaml,
)

#: Default trade-horizon (days) per style.
STYLE_HORIZON = {"day": 1, "swing": 14, "midterm": 60}
#: Minimum price rows a ticker needs before it can be scored.
MIN_HISTORY = 25
#: Regime-dependent feature-weight multipliers.
_REGIME_WEIGHTS = {
    "bull-trend": {"momentum": 1.3, "trend": 1.2, "low_volatility": 0.8},
    "bear-trend": {"momentum": 0.5, "trend": 0.7, "low_volatility": 2.0},
    "crisis": {"momentum": 0.3, "trend": 0.5, "low_volatility": 2.5},
    "range": {},
    "uncertain": {"momentum": 0.8, "trend": 0.8, "low_volatility": 1.2},
}


# --------------------------------------------------------------------------
# Configuration + results
# --------------------------------------------------------------------------


@dataclass(frozen=True)
class ThesisConfig:
    """Synthesis parameters.

    Attributes:
        momentum_window: Look-back (rows) for the momentum feature.
        base_weights: Feature weights before regime adjustment.
        fundamental_metric_substr: Substring identifying the earnings metric
            used for the fundamental flag (matched case-insensitively).
        atr_window: Look-back for the ATR used to derive stop/target.
    """

    momentum_window: int = 20
    base_weights: Mapping[str, float] = field(
        default_factory=lambda: {
            "momentum": 0.35,
            "trend": 0.30,
            "rel_strength": 0.20,
            "low_volatility": 0.10,
            "fundamental": 0.05,
        }
    )
    fundamental_metric_substr: str = "netincome"
    atr_window: int = 20


@dataclass
class ThesisPick:
    """One ranked long-side thesis pick."""

    ticker: str
    name: str
    direction: str
    score: float
    confidence: float
    last_close: float
    target_price: float
    stop_loss: float
    horizon_days: int
    rationale: str
    judge_consensus: float | None = None

    def to_document(self) -> dict[str, object]:
        """Render the pick as a spec ``picks[]`` entry."""
        return {
            "ticker": self.ticker,
            "name": self.name,
            "direction": self.direction,
            "score": round(self.score, 4),
            "confidence": round(self.confidence, 4),
            "last_close": round(self.last_close, 4),
            "target_price": round(self.target_price, 4),
            "stop_loss": round(self.stop_loss, 4),
            "horizon_days": self.horizon_days,
            "rationale": self.rationale,
            "judge_consensus": self.judge_consensus,
        }


@dataclass
class ThesisResult:
    """The full synthesized thesis for one market."""

    date: str
    market: str
    regime_ref: str
    picks: list[ThesisPick]
    universe_size: int

    @property
    def pick_count(self) -> int:
        """Number of picks in the result."""
        return len(self.picks)

    def to_document(self) -> dict[str, object]:
        """Render the spec ``thesis-{market}-{date}.yaml`` document."""
        return {
            "date": self.date,
            "market": self.market,
            "regime_ref": self.regime_ref,
            "pick_count": len(self.picks),
            "universe_size": self.universe_size,
            "picks": [p.to_document() for p in self.picks],
        }


# --------------------------------------------------------------------------
# Feature extraction
# --------------------------------------------------------------------------


@dataclass
class _Features:
    """Raw per-ticker features before cross-sectional ranking."""

    ticker: str
    name: str
    close: float
    momentum: float
    trend: float
    volatility: float
    atr: float
    fundamental: float


def _extract_features(
    history: pd.DataFrame, config: ThesisConfig, fundamental: float
) -> _Features | None:
    """Compute raw features for one ticker; ``None`` if history is too thin."""
    history = history.sort_values("date")
    closes = history["close"].astype(float).dropna()
    if len(closes) < MIN_HISTORY:
        return None
    close = float(closes.iloc[-1])
    window = min(config.momentum_window, len(closes) - 1)
    momentum = close / float(closes.iloc[-1 - window]) - 1.0
    ma20 = float(closes.tail(20).mean())
    trend = close / ma20 - 1.0
    returns = closes.pct_change().dropna()
    volatility = float(returns.tail(20).std()) if len(returns) >= 2 else 0.0
    atr = _atr(history, config.atr_window)
    name = str(history["name"].iloc[-1]) if "name" in history.columns else history.name
    return _Features(
        ticker=str(history["ticker"].iloc[-1]),
        name=str(name),
        close=close,
        momentum=momentum,
        trend=trend,
        volatility=volatility,
        atr=atr,
        fundamental=fundamental,
    )


def _atr(history: pd.DataFrame, window: int) -> float:
    """Average true range over the last ``window`` rows."""
    if not {"high", "low", "close"}.issubset(history.columns):
        return 0.0
    high = history["high"].astype(float)
    low = history["low"].astype(float)
    prev_close = history["close"].astype(float).shift(1)
    true_range = pd.concat(
        [high - low, (high - prev_close).abs(), (low - prev_close).abs()], axis=1
    ).max(axis=1)
    atr = true_range.tail(window).mean()
    return float(atr) if pd.notna(atr) else 0.0


# --------------------------------------------------------------------------
# Synthesizer
# --------------------------------------------------------------------------


class ThesisSynthesizer:
    """Ranks a universe into long-side thesis picks."""

    def __init__(self, config: ThesisConfig | None = None) -> None:
        self.config = config or ThesisConfig()

    def synthesize(
        self,
        eod: pd.DataFrame,
        *,
        market: str,
        universe: Sequence[str],
        regime: str = "range",
        fundamentals: Mapping[str, Mapping[str, float]] | None = None,
        top_n: int = 5,
        style: str = "swing",
        judge_fn: Callable[[ThesisPick], float] | None = None,
    ) -> ThesisResult:
        """Score ``universe`` against EOD history and return the top picks.

        Args:
            eod: Canonical EOD frame (multiple dates per ticker).
            market: ``"kr"`` or ``"us"``.
            universe: Candidate tickers (the user watchlist).
            regime: The market regime tag used to weight features.
            fundamentals: Optional ``{ticker: {metric: value}}`` map.
            top_n: Number of picks to return.
            style: Trade style — selects the horizon.
            judge_fn: Optional seam; if given, fills ``judge_consensus``.

        Raises:
            InsufficientDataError: If no universe ticker has enough history.
        """
        if eod.empty:
            raise InsufficientDataError("EOD frame has no rows")
        funds = fundamentals or {}
        feats: list[_Features] = []
        for ticker in universe:
            rows = eod[eod["ticker"].astype(str) == str(ticker)]
            if rows.empty:
                continue
            fundamental = self._fundamental_flag(funds.get(str(ticker), {}))
            extracted = _extract_features(rows, self.config, fundamental)
            if extracted is not None:
                feats.append(extracted)
        if not feats:
            raise InsufficientDataError(
                "no universe ticker had enough EOD history to score",
                context={"universe_size": len(universe)},
            )

        scored = self._score(feats, regime)
        date_str = pd.Timestamp(eod["date"].max()).date().isoformat()
        horizon = STYLE_HORIZON.get(style, STYLE_HORIZON["swing"])
        picks = [
            self._build_pick(feat, score, regime, horizon)
            for feat, score in scored[:top_n]
        ]
        if judge_fn is not None:
            for pick in picks:
                pick.judge_consensus = round(float(judge_fn(pick)), 4)
        return ThesisResult(
            date=date_str,
            market=market,
            regime_ref=regime,
            picks=picks,
            universe_size=len(feats),
        )

    def run(
        self,
        eod_path: Path,
        output_dir: Path,
        *,
        market: str,
        universe: Sequence[str],
        regime: str = "range",
        fundamentals: Mapping[str, Mapping[str, float]] | None = None,
        top_n: int = 5,
        style: str = "swing",
    ) -> Path:
        """Read an EOD Parquet artifact and write ``thesis-{market}-{date}.yaml``.

        Returns:
            The path of the written thesis YAML.
        """
        eod = read_eod_frame(eod_path)
        result = self.synthesize(
            eod,
            market=market,
            universe=universe,
            regime=regime,
            fundamentals=fundamentals,
            top_n=top_n,
            style=style,
        )
        return write_yaml(
            result.to_document(),
            output_dir / f"thesis-{market}-{result.date}.yaml",
        )

    # ------------------------------------------------------------ internals

    def _fundamental_flag(self, metrics: Mapping[str, float]) -> float:
        """Return 1.0 if a positive earnings-like metric exists, else 0.0."""
        needle = self.config.fundamental_metric_substr.lower()
        for metric, value in metrics.items():
            if needle in metric.lower() and value > 0:
                return 1.0
        return 0.0

    def _score(
        self, feats: list[_Features], regime: str
    ) -> list[tuple[_Features, float]]:
        """Percentile-rank features cross-sectionally and combine with weights."""
        weights = dict(self.config.base_weights)
        for key, mult in _REGIME_WEIGHTS.get(regime, {}).items():
            weights[key] = weights.get(key, 0.0) * mult

        ranks = {
            "momentum": _percentile_rank([f.momentum for f in feats]),
            "trend": _percentile_rank([f.trend for f in feats]),
            "rel_strength": _percentile_rank([f.momentum for f in feats]),
            "low_volatility": _percentile_rank([-f.volatility for f in feats]),
            "fundamental": [f.fundamental for f in feats],
        }
        total_weight = sum(weights.values()) or 1.0
        scored: list[tuple[_Features, float]] = []
        for i, feat in enumerate(feats):
            raw = sum(weights.get(k, 0.0) * ranks[k][i] for k in ranks)
            scored.append((feat, raw / total_weight))
        scored.sort(key=lambda pair: (pair[1], pair[0].ticker), reverse=True)
        return scored

    def _build_pick(
        self, feat: _Features, score: float, regime: str, horizon: int
    ) -> ThesisPick:
        """Derive a pick (stop/target from ATR) from a scored feature row."""
        if feat.atr > 0:
            stop_loss = max(feat.close - 2.0 * feat.atr, feat.close * 0.5)
            target_price = feat.close + 3.0 * feat.atr
        else:  # ATR unavailable — fall back to fixed percentage bands.
            stop_loss = feat.close * 0.92
            target_price = feat.close * 1.12
        rationale = (
            f"momentum {feat.momentum:+.1%}, "
            f"{'above' if feat.trend >= 0 else 'below'} MA20 ({feat.trend:+.1%}), "
            f"20d vol {feat.volatility:.2%}, regime {regime}"
        )
        return ThesisPick(
            ticker=feat.ticker,
            name=feat.name,
            direction="BUY",
            score=score,
            confidence=round(min(1.0, max(0.0, score)), 4),
            last_close=feat.close,
            target_price=target_price,
            stop_loss=stop_loss,
            horizon_days=horizon,
            rationale=rationale,
        )


def _percentile_rank(values: Sequence[float]) -> list[float]:
    """Return the percentile rank in [0, 1] of each value within ``values``.

    Tied values receive the average of the ranks they would occupy, so an
    arbitrary sort order never breaks a cross-sectional tie.
    """
    n = len(values)
    if n == 1:
        return [1.0]
    order = sorted(range(n), key=lambda i: values[i])
    ranks = [0.0] * n
    i = 0
    while i < n:
        j = i
        while j + 1 < n and values[order[j + 1]] == values[order[i]]:
            j += 1
        average_position = (i + j) / 2.0
        for k in range(i, j + 1):
            ranks[order[k]] = average_position / (n - 1)
        i = j + 1
    return ranks
