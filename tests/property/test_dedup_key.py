"""Hypothesis property tests for the KIS dedup key.

Invariants:
    1. Same inputs => same 16-char key (deterministic).
    2. Different broker => different key.
    3. Different attempt => different key.
    4. Different workflow_id or task_id => different key (no collision in
       practice over Hypothesis's search space).
    5. Length is always exactly 16 hex characters.
"""

from __future__ import annotations

from hypothesis import given, settings
from hypothesis import strategies as st

from engine.dedup_manager import compute_dedup_key

_brokers = st.sampled_from(["kis", "alpaca", "ibkr", "kiwoom", "ls"])
_workflow_ids = st.text(
    alphabet=st.characters(min_codepoint=33, max_codepoint=126, blacklist_characters="|"),
    min_size=1,
    max_size=64,
)
_task_ids = _workflow_ids
_attempts = st.integers(min_value=1, max_value=10)


@settings(max_examples=200)
@given(
    broker=_brokers,
    workflow_id=_workflow_ids,
    task_id=_task_ids,
    attempt=_attempts,
)
def test_dedup_key_is_deterministic(
    broker: str, workflow_id: str, task_id: str, attempt: int
) -> None:
    k1 = compute_dedup_key(broker, workflow_id, task_id, attempt)
    k2 = compute_dedup_key(broker, workflow_id, task_id, attempt)
    assert k1 == k2


@settings(max_examples=200)
@given(
    broker=_brokers,
    workflow_id=_workflow_ids,
    task_id=_task_ids,
    attempt=_attempts,
)
def test_dedup_key_length_is_sixteen(
    broker: str, workflow_id: str, task_id: str, attempt: int
) -> None:
    k = compute_dedup_key(broker, workflow_id, task_id, attempt)
    assert len(k) == 16


@settings(max_examples=200)
@given(
    broker=_brokers,
    workflow_id=_workflow_ids,
    task_id=_task_ids,
    attempt=_attempts,
)
def test_dedup_key_is_hex(
    broker: str, workflow_id: str, task_id: str, attempt: int
) -> None:
    k = compute_dedup_key(broker, workflow_id, task_id, attempt)
    int(k, 16)  # Raises if non-hex.


@settings(max_examples=200)
@given(
    workflow_id=_workflow_ids,
    task_id=_task_ids,
    attempt=_attempts,
)
def test_dedup_key_differs_by_broker(
    workflow_id: str, task_id: str, attempt: int
) -> None:
    k_kis = compute_dedup_key("kis", workflow_id, task_id, attempt)
    k_alp = compute_dedup_key("alpaca", workflow_id, task_id, attempt)
    assert k_kis != k_alp


@settings(max_examples=200)
@given(
    broker=_brokers,
    workflow_id=_workflow_ids,
    task_id=_task_ids,
    attempt_a=_attempts,
    attempt_b=_attempts,
)
def test_dedup_key_differs_by_attempt_when_attempts_differ(
    broker: str,
    workflow_id: str,
    task_id: str,
    attempt_a: int,
    attempt_b: int,
) -> None:
    k_a = compute_dedup_key(broker, workflow_id, task_id, attempt_a)
    k_b = compute_dedup_key(broker, workflow_id, task_id, attempt_b)
    if attempt_a == attempt_b:
        assert k_a == k_b
    else:
        assert k_a != k_b
