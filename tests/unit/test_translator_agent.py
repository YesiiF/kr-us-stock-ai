"""Tests for engine.translator."""

from __future__ import annotations

from pathlib import Path

import pytest

from engine._errors import EngineError
from engine.translator import (
    Glossary,
    GlossaryEntry,
    apply_glossary_terms,
    detect_untranslated_glossary_terms,
    load_glossary,
)


def _glossary(d: dict[str, str]) -> Glossary:
    return Glossary.from_dict(d)


def test_glossary_entry_preserve_when_equal() -> None:
    e = GlossaryEntry(en="SOT", ko="SOT")
    assert e.preserve is True


def test_glossary_entry_not_preserve_when_translated() -> None:
    e = GlossaryEntry(en="Order", ko="주문(Order)")
    assert e.preserve is False


def test_apply_glossary_substitutes_translated_terms() -> None:
    g = _glossary({"Order": "주문", "Position": "포지션"})
    out = apply_glossary_terms("Place an Order and update Position.", g)
    assert "주문" in out
    assert "포지션" in out
    assert "Order" not in out
    assert "Position" not in out


def test_apply_glossary_preserves_english_when_mapped_to_self() -> None:
    g = _glossary({"SOT": "SOT", "RLM": "RLM"})
    out = apply_glossary_terms("Touch SOT or RLM only via the engine.", g)
    assert out == "Touch SOT or RLM only via the engine."


def test_apply_glossary_longest_match_first() -> None:
    """Longer keys should substitute before shorter ones to avoid clobber."""
    g = _glossary({
        "Single Source of Truth": "단일 소스 오브 트루스(SSoT)",
        "Truth": "진실",
    })
    out = apply_glossary_terms("The Single Source of Truth is one file.", g)
    assert "단일 소스 오브 트루스(SSoT)" in out
    # The standalone "Truth" inside the longer phrase must NOT be touched.
    assert "단일 소스 오브 트루스(SSoT)" in out
    assert out.count("진실") == 0  # No standalone "Truth" left to substitute.


def test_apply_glossary_case_insensitive_option() -> None:
    g = _glossary({"Position": "포지션"})
    out = apply_glossary_terms("position and Position both", g, case_sensitive=False)
    assert "포지션" in out
    assert "Position" not in out


def test_apply_glossary_on_empty_text_returns_empty() -> None:
    g = _glossary({"x": "y"})
    assert apply_glossary_terms("", g) == ""


def test_detect_untranslated_returns_drift_terms() -> None:
    g = _glossary({"Order": "주문", "Position": "포지션"})
    drift = detect_untranslated_glossary_terms(
        "Place an Order and update Position.", g
    )
    assert sorted(drift) == ["Order", "Position"]


def test_detect_untranslated_skips_preserve_entries() -> None:
    g = _glossary({"SOT": "SOT", "Order": "주문"})
    drift = detect_untranslated_glossary_terms(
        "Touch SOT but translate Order.", g
    )
    assert drift == ["Order"]


def test_detect_untranslated_empty_when_all_translated() -> None:
    g = _glossary({"Order": "주문"})
    drift = detect_untranslated_glossary_terms("주문 처리 완료.", g)
    assert drift == []


def test_load_glossary_round_trips(tmp_path: Path) -> None:
    p = tmp_path / "glossary.yaml"
    p.write_text(
        '"SOT": "SOT"\n"Order": "주문"\n',
        encoding="utf-8",
    )
    g = load_glossary(p)
    assert len(g.entries) == 2
    assert g.by_en["SOT"].preserve is True
    assert g.by_en["Order"].ko == "주문"


def test_load_glossary_missing_file_raises(tmp_path: Path) -> None:
    with pytest.raises(EngineError):
        load_glossary(tmp_path / "no-such.yaml")


def test_load_glossary_bad_yaml_raises(tmp_path: Path) -> None:
    p = tmp_path / "g.yaml"
    p.write_text(":: not yaml ::", encoding="utf-8")
    with pytest.raises(EngineError):
        load_glossary(p)


def test_load_glossary_non_mapping_raises(tmp_path: Path) -> None:
    p = tmp_path / "g.yaml"
    p.write_text("- just a list\n- of items\n", encoding="utf-8")
    with pytest.raises(EngineError):
        load_glossary(p)


def test_load_glossary_non_string_value_raises(tmp_path: Path) -> None:
    p = tmp_path / "g.yaml"
    p.write_text('"Order": 123\n', encoding="utf-8")
    with pytest.raises(EngineError):
        load_glossary(p)


def test_load_glossary_empty_file_returns_empty_glossary(tmp_path: Path) -> None:
    p = tmp_path / "g.yaml"
    p.write_text("", encoding="utf-8")
    g = load_glossary(p)
    assert len(g.entries) == 0


def test_project_glossary_loads_successfully() -> None:
    """Regression: the project's own translations/glossary.yaml must parse."""
    root = Path(__file__).resolve().parents[2]
    glossary_path = root / "translations" / "glossary.yaml"
    if not glossary_path.exists():
        pytest.skip("project glossary not present")
    g = load_glossary(glossary_path)
    # Sanity: parent + child entries should both be present.
    assert "SOT" in g.by_en
    assert "Knight Capital" in g.by_en
