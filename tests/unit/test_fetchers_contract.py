"""Integration: F-1 contracts verify real fetcher artifacts (V0/V1/V2).

Proves the contracts filled for the F-1 data layer actually pass the
deterministic VerificationRunner against artifacts the fetchers produce,
and fail when a sidecar is malformed.
"""

from __future__ import annotations

import json
import shutil
from datetime import date
from pathlib import Path
from typing import Any

from engine.contracts import ContractLoader
from engine.fetchers import EodFetcher, EodRequest
from engine.fetchers.sources import FixtureSource
from engine.run_verification import VerificationRunner

_PROJECT_ROOT = Path(__file__).parent.parent.parent
_REQ = EodRequest(markets=("kospi",), start=date(2026, 5, 19), end=date(2026, 5, 19))


def _valid_eod_row() -> dict[str, Any]:
    return {
        "date": "2026-05-19",
        "ticker": "005930",
        "name": "Samsung",
        "market": "kospi",
        "open": 71000,
        "high": 72000,
        "low": 70500,
        "close": 71500,
        "volume": 12_000_000,
        "value": 8.58e11,
        "market_cap": 4.26e14,
        "shares_outstanding": 5_969_782_550,
        "source_name": "fixture",
        "fetched_at": "2026-05-20T00:00:00+00:00",
    }


def _isolated_root(tmp_path: Path) -> Path:
    """Build a workflow root with the schema the contract's V1 references."""
    (tmp_path / "contracts").mkdir()
    shutil.copy(
        _PROJECT_ROOT / "contracts" / "fetch-metadata.schema.json",
        tmp_path / "contracts" / "fetch-metadata.schema.json",
    )
    return tmp_path


def test_kr_eod_contract_passes_against_real_artifact(tmp_path: Path) -> None:
    root = _isolated_root(tmp_path)
    EodFetcher("kr", [FixtureSource("krx", rows=[_valid_eod_row()])]).run(
        _REQ, root / "outputs"
    )
    contract = ContractLoader(_PROJECT_ROOT / "contracts").load("data-fetch-kr-eod")
    result = VerificationRunner(root).run_all(contract)
    assert result.passed, result.failed_layers


def test_kr_eod_contract_fails_on_zero_row_count(tmp_path: Path) -> None:
    root = _isolated_root(tmp_path)
    (root / "outputs").mkdir()
    # Schema-valid sidecar, but row_count violates the V2 `gt 0` rule.
    (root / "outputs" / "kr-eod-2026-05-19.metadata.json").write_text(
        json.dumps(
            {
                "fetcher": "kr-eod-fetcher",
                "source_used": "krx",
                "sources_tried": ["krx"],
                "row_count": 0,
                "fetched_at": "2026-05-20T00:00:00+00:00",
                "request_summary": {"type": "EodRequest"},
                "failover_notes": [],
            }
        ),
        encoding="utf-8",
    )
    contract = ContractLoader(_PROJECT_ROOT / "contracts").load("data-fetch-kr-eod")
    result = VerificationRunner(root).run_all(contract)
    assert not result.passed
    assert "V2" in result.failed_layers
