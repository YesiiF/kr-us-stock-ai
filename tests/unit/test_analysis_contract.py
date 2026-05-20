"""Integration: F-2 contracts verify real analysis artifacts (V0/V1/V2).

Chains regime -> thesis -> sizing end to end, then proves each task's
filled contract passes the deterministic VerificationRunner against the
artifact the module produced.
"""

from __future__ import annotations

import shutil
from pathlib import Path

import numpy as np
import pandas as pd

from engine.analysis.regime import RegimeClassifier
from engine.analysis.sizing import RiskSizer
from engine.analysis.thesis import ThesisSynthesizer
from engine.contracts import ContractLoader
from engine.run_verification import VerificationRunner

_PROJECT_ROOT = Path(__file__).parent.parent.parent
_SCHEMAS = ("regime.schema.json", "thesis.schema.json", "orders.schema.json")


def _isolated_root(tmp_path: Path) -> Path:
    """Build a workflow root carrying the schemas the V1 layers reference."""
    (tmp_path / "contracts").mkdir()
    for name in _SCHEMAS:
        shutil.copy(
            _PROJECT_ROOT / "contracts" / name, tmp_path / "contracts" / name
        )
    return tmp_path


def _macro_parquet(path: Path) -> None:
    rows: list[dict[str, object]] = []
    dates = pd.date_range("2025-01-01", periods=250, freq="B")
    equity = np.linspace(100, 200, 250)
    for d, v in zip(dates, equity, strict=True):
        iso = d.date().isoformat()
        rows.append({"date": iso, "series_id": "SP500", "value": float(v)})
        rows.append({"date": iso, "series_id": "VIXCLS", "value": 16.0})
    path.parent.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(rows).to_parquet(path, index=False, engine="pyarrow")


def _eod_parquet(path: Path) -> None:
    rows: list[dict[str, object]] = []
    dates = pd.date_range(end="2026-05-19", periods=40, freq="B")
    for ticker, closes in (
        ("UP", np.linspace(100, 150, 40)),
        ("DOWN", np.linspace(150, 100, 40)),
    ):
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
    path.parent.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(rows).to_parquet(path, index=False, engine="pyarrow")


def test_f2_contracts_pass_against_real_artifacts(tmp_path: Path) -> None:
    root = _isolated_root(tmp_path)
    outputs = root / "outputs"
    loader = ContractLoader(_PROJECT_ROOT / "contracts")
    runner = VerificationRunner(root)

    # regime
    _macro_parquet(root / "macro.parquet")
    RegimeClassifier().run(root / "macro.parquet", outputs)
    regime = runner.run_all(loader.load("regime-classifier"))
    assert regime.passed, regime.failed_layers

    # thesis
    _eod_parquet(root / "us-eod.parquet")
    thesis_path = ThesisSynthesizer().run(
        root / "us-eod.parquet", outputs, market="us", universe=["UP", "DOWN"], top_n=2
    )
    thesis = runner.run_all(loader.load("thesis-synthesizer"))
    assert thesis.passed, thesis.failed_layers

    # sizing
    RiskSizer().run(thesis_path, outputs, capital=100_000)
    orders = runner.run_all(loader.load("risk-sizer"))
    assert orders.passed, orders.failed_layers
