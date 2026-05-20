"""Glossary-driven translator helpers.

The actual EN→KO translation is performed by the @translator subagent
(Anthropic LLM call). This module provides the deterministic pieces:

    1. Glossary loading and validation (against translations/glossary.yaml).
    2. Term substitution: replace English glossary terms in a Korean draft
       with the canonical Korean form (or leave them in English if the
       glossary entry maps to itself).
    3. Drift detection: find glossary terms that should have been
       translated/preserved but weren't.

Glossary format (translations/glossary.yaml)::

    "English term": "Korean translation"            # translated
    "English term": "English term"                  # preserve (keep English)
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path

import yaml

from engine._errors import EngineError


@dataclass(frozen=True)
class GlossaryEntry:
    """One glossary entry."""

    en: str
    ko: str

    @property
    def preserve(self) -> bool:
        """True if the entry maps to itself (keep English)."""
        return self.en == self.ko


@dataclass(frozen=True)
class Glossary:
    """Loaded glossary."""

    entries: tuple[GlossaryEntry, ...]
    by_en: dict[str, GlossaryEntry] = field(default_factory=dict)

    @classmethod
    def from_dict(cls, raw: dict[str, str]) -> Glossary:
        entries = tuple(GlossaryEntry(en=k, ko=v) for k, v in raw.items())
        by_en = {e.en: e for e in entries}
        return cls(entries=entries, by_en=by_en)


def load_glossary(path: Path) -> Glossary:
    """Load translations/glossary.yaml; raise EngineError on malformed input."""
    if not path.exists():
        raise EngineError(
            f"Glossary file not found at {path}",
            context={"path": str(path)},
        )
    try:
        raw = yaml.safe_load(path.read_text(encoding="utf-8"))
    except yaml.YAMLError as e:
        raise EngineError(f"Glossary YAML parse error: {e}") from e

    if raw is None:
        raw = {}
    if not isinstance(raw, dict):
        raise EngineError(
            "Glossary root must be a mapping of {English: Korean}",
            context={"path": str(path)},
        )
    for k, v in raw.items():
        if not isinstance(k, str) or not isinstance(v, str):
            raise EngineError(
                "Glossary keys and values must be strings",
                context={"key": repr(k), "value": repr(v)},
            )
        if not k.strip():
            raise EngineError("Glossary keys must be non-empty")
    return Glossary.from_dict(raw)


def apply_glossary_terms(
    text: str,
    glossary: Glossary,
    *,
    case_sensitive: bool = True,
) -> str:
    """Replace English glossary terms in text with their canonical Korean form.

    Longest-match-first so that overlapping terms substitute correctly
    (e.g., "Single Source of Truth" before "SOT").

    Args:
        text: Korean draft text that may still contain raw English terms.
        glossary: Loaded glossary.
        case_sensitive: If False, match case-insensitively (but preserve
            the glossary's exact target form).

    Returns:
        Text with substitutions applied.
    """
    if not text or not glossary.entries:
        return text

    # Sort by descending length so longer terms win.
    entries = sorted(glossary.entries, key=lambda e: -len(e.en))
    flags = 0 if case_sensitive else re.IGNORECASE
    result = text
    for entry in entries:
        if entry.preserve:
            continue  # No substitution; English form is canonical.
        pattern = re.compile(re.escape(entry.en), flags)
        result = pattern.sub(entry.ko, result)
    return result


def detect_untranslated_glossary_terms(
    text: str,
    glossary: Glossary,
    *,
    case_sensitive: bool = True,
) -> list[str]:
    """Return glossary EN terms that still appear in `text` but shouldn't.

    A term "should" be substituted iff its glossary entry is NOT a
    preserve-as-English mapping.
    """
    flags = 0 if case_sensitive else re.IGNORECASE
    drift: list[str] = []
    for entry in glossary.entries:
        if entry.preserve:
            continue
        if re.search(re.escape(entry.en), text, flags=flags):
            drift.append(entry.en)
    return drift
