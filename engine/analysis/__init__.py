"""F-2 analysis layer — regime classification, thesis synthesis, risk sizing.

Turns F-1 fetcher artifacts (EOD / macro Parquet, fundamentals SQLite) into
planning artifacts: ``regime-{date}.yaml``, ``thesis-{market}-{date}.yaml``,
and ``orders-{market}-{date}.yaml``. Every module is deterministic; LLM
judgement enters only via the thesis ``judge_fn`` seam. See
:mod:`engine.analysis._base` for the design.
"""

from __future__ import annotations

from engine.analysis._base import (
    AnalysisError,
    InsufficientDataError,
    StaleDataError,
    assert_fresh,
    pivot_macro,
    read_eod_frame,
    read_latest_fundamentals,
    read_macro_frame,
    write_yaml,
)
from engine.analysis.regime import (
    GLOBAL_REGIMES,
    MIN_CONFIDENCE,
    TREND_REGIMES,
    MarketRegime,
    MarketSeries,
    RegimeClassifier,
    RegimeConfig,
    RegimeResult,
    cusum_change_point,
)
from engine.analysis.sizing import (
    KELLY_CAP,
    SECTOR_CAP,
    SIZING_METHODS,
    Order,
    OrderResult,
    RiskSizer,
    SizingConfig,
    SizingInput,
    from_thesis,
)
from engine.analysis.thesis import (
    STYLE_HORIZON,
    ThesisConfig,
    ThesisPick,
    ThesisResult,
    ThesisSynthesizer,
)

__all__ = [
    # base
    "AnalysisError",
    "InsufficientDataError",
    "StaleDataError",
    "assert_fresh",
    "read_eod_frame",
    "read_macro_frame",
    "read_latest_fundamentals",
    "pivot_macro",
    "write_yaml",
    # regime
    "RegimeClassifier",
    "RegimeConfig",
    "RegimeResult",
    "MarketRegime",
    "MarketSeries",
    "cusum_change_point",
    "TREND_REGIMES",
    "GLOBAL_REGIMES",
    "MIN_CONFIDENCE",
    # thesis
    "ThesisSynthesizer",
    "ThesisConfig",
    "ThesisResult",
    "ThesisPick",
    "STYLE_HORIZON",
    # sizing
    "RiskSizer",
    "SizingConfig",
    "SizingInput",
    "Order",
    "OrderResult",
    "from_thesis",
    "SIZING_METHODS",
    "KELLY_CAP",
    "SECTOR_CAP",
]
