"""Translator runtime for the @translator subagent.

Provides the glossary loader, term-substitution helper, and a drift
detector used by the subagent's self-review pass.
"""

from __future__ import annotations

from engine.translator.translator_agent import (
    Glossary,
    GlossaryEntry,
    apply_glossary_terms,
    detect_untranslated_glossary_terms,
    load_glossary,
)

__all__ = [
    "Glossary",
    "GlossaryEntry",
    "apply_glossary_terms",
    "detect_untranslated_glossary_terms",
    "load_glossary",
]
