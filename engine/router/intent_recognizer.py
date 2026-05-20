"""Semantic intent recognizer for the `/start` router.

Rule-based pipeline (no LLM call — anchor ② local-only, P1 prevention):

    1. Normalize: NFC unicode + lowercase + strip punctuation + collapse
       whitespace.
    2. Tokenize: whitespace + Korean morpheme boundaries (light — split
       on whitespace; trailing particles like 하자/해줘/해라 stripped).
    3. Verb classification: START / STATUS / STOP / RUN / SHOW
       (extracted from a verb-class lexicon).
    4. Subject classification: which ProductMode the user is asking about,
       derived from each `ProductModeSpec.aliases_{ko,en}` plus the mode
       enum value itself.
    5. Intent assembly: (verb_class, subject_mode_or_none).

The recognizer is **deterministic** for testability. A `recognize` call
on the same input always returns the same `Intent`.
"""

from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass
from enum import StrEnum

from engine.router.product_modes import PRODUCT_MODE_REGISTRY, ProductMode


class IntentVerb(StrEnum):
    """The action category derived from the user's verb."""

    START = "start"
    STATUS = "status"
    STOP = "stop"
    RUN = "run"
    SHOW = "show"
    INFRASTRUCTURE = "infrastructure"  # special: rebuild request — refused
    UNKNOWN = "unknown"


@dataclass(frozen=True)
class Intent:
    """Recognized intent."""

    verb: IntentVerb
    mode: ProductMode | None
    raw: str
    normalized: str
    matched_aliases: tuple[str, ...]


# Verb-class lexicon. Note these are *patterns*, not hardcoded full
# commands — they match as morphemes inside the normalized command.
_VERB_PATTERNS: dict[IntentVerb, tuple[str, ...]] = {
    IntentVerb.START: (
        "시작",
        "출발",
        "개시",
        "런칭",
        "kick off",
        "kick-off",
        "kickoff",
        "start",
        "begin",
        "launch",
        "go",
        "run",      # caught here too for "let's run the workflow"
        "execute",
    ),
    IntentVerb.STATUS: (
        "상태",
        "현재",
        "어디",
        "status",
        "where",
        "current",
        "now",
        "show me state",
    ),
    IntentVerb.STOP: (
        "멈춤",
        "정지",
        "중단",
        "정지해",
        "halt",
        "stop",
        "kill",
        "abort",
        "terminate",
    ),
    IntentVerb.SHOW: (
        "보여",
        "표시",
        "출력",
        "show",
        "display",
        "list",
        "print",
    ),
    IntentVerb.INFRASTRUCTURE: (
        # Phrases that imply infrastructure rebuild — must be REJECTED.
        "infrastructure",
        "infra build",
        "infra-build",
        "rebuild",
        "재빌드",
        "재구축",
        "regenerate",
        "재생성",
        "engine 재",
        "regenerate agents",
        "regen agents",
    ),
}

_PUNCTUATION_RE = re.compile(r"[^\w가-힣\s/-]+", re.UNICODE)
_WHITESPACE_RE = re.compile(r"\s+")
_TRAILING_PARTICLES = (
    "해줘", "해주세요", "해라", "하자", "할래", "할까", "할까요",
)


def _normalize(text: str) -> str:
    """Normalize a raw command string deterministically."""
    if not text:
        return ""
    # NFC unicode normalization (Korean composed form).
    text = unicodedata.normalize("NFC", text)
    text = text.lower()
    text = _PUNCTUATION_RE.sub(" ", text)
    text = _WHITESPACE_RE.sub(" ", text).strip()
    # Strip a trailing Korean particle if present.
    for suf in _TRAILING_PARTICLES:
        if text.endswith(suf):
            text = text[: -len(suf)].rstrip()
            break
    return text


def _find_verbs(normalized: str) -> list[IntentVerb]:
    """Return all verb classes whose patterns appear in the text."""
    hits: list[IntentVerb] = []
    for verb, patterns in _VERB_PATTERNS.items():
        for pat in patterns:
            if pat in normalized:
                hits.append(verb)
                break
    return hits


def _alias_pool() -> list[tuple[str, ProductMode]]:
    """Return (alias_lowercased, mode) pairs from all product modes.

    Longer aliases are checked first so that a multi-token alias wins
    over an overlapping shorter one.
    """
    pairs: list[tuple[str, ProductMode]] = []
    for spec in PRODUCT_MODE_REGISTRY:
        pairs.append((spec.mode.value, spec.mode))
        for alias in spec.aliases_ko + spec.aliases_en:
            pairs.append((alias.lower(), spec.mode))
    # Stable longest-first sort.
    pairs.sort(key=lambda p: (-len(p[0]), p[0]))
    return pairs


_ALIAS_POOL = _alias_pool()


def _find_subjects(normalized: str) -> tuple[ProductMode | None, tuple[str, ...]]:
    """Return (subject_mode_or_none, matched_aliases tuple).

    A single ProductMode is picked: the one with the most distinct
    longest-alias hits. Ties are broken by registry order.
    """
    hit_count: dict[ProductMode, int] = {}
    matched: list[str] = []
    for alias, mode in _ALIAS_POOL:
        if alias and alias in normalized:
            hit_count[mode] = hit_count.get(mode, 0) + 1
            matched.append(alias)
    if not hit_count:
        return (None, ())

    # Pick highest hit; on tie, the first registry-order mode wins.
    best: ProductMode | None = None
    best_score = -1
    for spec in PRODUCT_MODE_REGISTRY:
        score = hit_count.get(spec.mode, 0)
        if score > best_score:
            best = spec.mode
            best_score = score
    return (best, tuple(matched))


class IntentRecognizer:
    """Rule-based, deterministic semantic recognizer for /start commands."""

    def recognize(self, command: str) -> Intent:
        normalized = _normalize(command)
        if not normalized:
            return Intent(
                verb=IntentVerb.UNKNOWN,
                mode=None,
                raw=command,
                normalized=normalized,
                matched_aliases=(),
            )

        verbs = _find_verbs(normalized)
        subject, aliases = _find_subjects(normalized)

        # Infrastructure intent takes priority — REFUSAL signal.
        if IntentVerb.INFRASTRUCTURE in verbs:
            return Intent(
                verb=IntentVerb.INFRASTRUCTURE,
                mode=None,
                raw=command,
                normalized=normalized,
                matched_aliases=aliases,
            )

        if not verbs:
            # No verb but a clear subject → treat as a request to show /
            # invoke that mode (e.g. "status" alone, "대시보드" alone).
            verb = IntentVerb.SHOW if subject else IntentVerb.UNKNOWN
        else:
            # Deterministic priority: START > STATUS > STOP > SHOW.
            for v in (
                IntentVerb.START,
                IntentVerb.STATUS,
                IntentVerb.STOP,
                IntentVerb.SHOW,
            ):
                if v in verbs:
                    verb = v
                    break
            else:
                verb = IntentVerb.UNKNOWN

        return Intent(
            verb=verb,
            mode=subject,
            raw=command,
            normalized=normalized,
            matched_aliases=aliases,
        )
