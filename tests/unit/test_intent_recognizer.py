"""Tests for engine.router.intent_recognizer."""

from __future__ import annotations

import pytest

from engine.router.intent_recognizer import (
    Intent,
    IntentRecognizer,
    IntentVerb,
)
from engine.router.product_modes import ProductMode


@pytest.fixture
def recognizer() -> IntentRecognizer:
    return IntentRecognizer()


# --------------------------------------------------------------- START verbs


@pytest.mark.parametrize(
    "command",
    [
        "시작하자",
        "시작",
        "start",
        "let's start",
        "begin",
        "launch",
        "워크플로우를 시작하자",
        "작업을 시작하자",
        "START THE WORKFLOW",
    ],
)
def test_start_verb_recognized(recognizer: IntentRecognizer, command: str) -> None:
    assert recognizer.recognize(command).verb is IntentVerb.START


# --------------------------------------------------------------- STATUS verbs


@pytest.mark.parametrize(
    "command",
    [
        "현재 상태",
        "status",
        "where are we",
        "show me state",
        "current",
    ],
)
def test_status_verb_recognized(recognizer: IntentRecognizer, command: str) -> None:
    assert recognizer.recognize(command).verb in (IntentVerb.STATUS, IntentVerb.SHOW)


# --------------------------------------------------------------- STOP verbs


@pytest.mark.parametrize(
    "command",
    ["stop", "halt", "kill", "정지", "중단", "abort"],
)
def test_stop_verb_recognized(recognizer: IntentRecognizer, command: str) -> None:
    assert recognizer.recognize(command).verb is IntentVerb.STOP


# --------------------------------------------------------------- Subject extraction


@pytest.mark.parametrize(
    ("command", "expected"),
    [
        ("페이퍼 트레이딩 시작", ProductMode.PAPER_TRADE_START),
        ("paper trade start", ProductMode.PAPER_TRADE_START),
        ("start paper", ProductMode.PAPER_TRADE_START),
        ("라이브 승급", ProductMode.LIVE_PROMOTE),
        ("promote to live", ProductMode.LIVE_PROMOTE),
        ("리플레이 시작", ProductMode.REPLAY_QUARTERLY),
        ("show replay", ProductMode.REPLAY_QUARTERLY),
        ("비용 리포트", ProductMode.COST_REPORT),
        ("show cost", ProductMode.COST_REPORT),
        ("페이퍼 라이브 비교", ProductMode.PAPER_VS_LIVE_DIVERGENCE),
        ("divergence", ProductMode.PAPER_VS_LIVE_DIVERGENCE),
        ("dr drill", ProductMode.DR_MOCK_DRILL),
        ("재해 복구 훈련", ProductMode.DR_MOCK_DRILL),
        ("시크릿 회전", ProductMode.SECRET_ROTATE),
        ("rotate the secret", ProductMode.SECRET_ROTATE),
        ("kill switch test", ProductMode.KILL_SWITCH_TEST),
        ("킬스위치 모의", ProductMode.KILL_SWITCH_TEST),
        ("상태", ProductMode.CURRENT_STATE),
        ("status", ProductMode.CURRENT_STATE),
        ("대시보드 열기", ProductMode.DASHBOARD),
        ("dashboard", ProductMode.DASHBOARD),
    ],
)
def test_subject_extracted(
    recognizer: IntentRecognizer, command: str, expected: ProductMode
) -> None:
    intent = recognizer.recognize(command)
    assert intent.mode is expected


def test_bare_verb_gives_no_subject(recognizer: IntentRecognizer) -> None:
    """`시작` alone has no subject → mode is None (falls to onboarding)."""
    intent = recognizer.recognize("시작하자")
    assert intent.verb is IntentVerb.START
    assert intent.mode is None


def test_empty_command_returns_unknown(recognizer: IntentRecognizer) -> None:
    intent = recognizer.recognize("")
    assert intent.verb is IntentVerb.UNKNOWN
    assert intent.mode is None


def test_whitespace_only_returns_unknown(recognizer: IntentRecognizer) -> None:
    intent = recognizer.recognize("    \n   ")
    assert intent.verb is IntentVerb.UNKNOWN


def test_punctuation_normalized(recognizer: IntentRecognizer) -> None:
    intent = recognizer.recognize("시작!!! 대시보드???")
    assert intent.verb is IntentVerb.START
    assert intent.mode is ProductMode.DASHBOARD


def test_korean_trailing_particles_stripped(recognizer: IntentRecognizer) -> None:
    """`해줘 / 해라 / 하자` trailing particles must not change recognition."""
    for tail in ("", " 해줘", " 해주세요", " 해라", " 하자"):
        intent = recognizer.recognize(f"대시보드 열기{tail}")
        assert intent.mode is ProductMode.DASHBOARD


# --------------------------------------------------------------- Infrastructure refusal


@pytest.mark.parametrize(
    "command",
    [
        "infrastructure rebuild",
        "재빌드해줘",
        "engine 재구축",
        "regenerate agents",
        "infra build please",
        "rebuild the engine",
    ],
)
def test_infrastructure_intent_detected(
    recognizer: IntentRecognizer, command: str
) -> None:
    intent = recognizer.recognize(command)
    assert intent.verb is IntentVerb.INFRASTRUCTURE
    assert intent.mode is None  # never resolves to a product mode


# --------------------------------------------------------------- Edge cases


def test_recognition_is_deterministic(recognizer: IntentRecognizer) -> None:
    cmd = "페이퍼 트레이딩 시작해줘"
    a = recognizer.recognize(cmd)
    b = recognizer.recognize(cmd)
    assert a == b


def test_unicode_nfc_normalization(recognizer: IntentRecognizer) -> None:
    """Decomposed Hangul (NFD) is normalized to composed (NFC)."""
    # NFD form of "시작" — Hangul syllable decomposed into jamo.
    nfd = "시작"  # ㅅ ㅣ ㅈ ㅏ ㄱ — "시작" decomposed.
    intent = recognizer.recognize(nfd)
    assert intent.verb is IntentVerb.START


def test_long_phrase_with_mixed_languages(recognizer: IntentRecognizer) -> None:
    intent = recognizer.recognize(
        "Now let's start the paper trading workflow please"
    )
    assert intent.verb is IntentVerb.START
    assert intent.mode is ProductMode.PAPER_TRADE_START


def test_only_subject_no_verb(recognizer: IntentRecognizer) -> None:
    """Subject alone → SHOW verb, that mode dispatched."""
    intent = recognizer.recognize("dashboard")
    assert intent.mode is ProductMode.DASHBOARD
    assert intent.verb in (IntentVerb.SHOW, IntentVerb.START)


def test_intent_carries_normalized_and_raw(recognizer: IntentRecognizer) -> None:
    intent = recognizer.recognize("Start!!! ")
    assert isinstance(intent, Intent)
    assert intent.raw == "Start!!! "
    assert "start" in intent.normalized
