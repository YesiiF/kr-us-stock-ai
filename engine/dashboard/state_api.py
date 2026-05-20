"""Read-only SOT view-model builders for the dashboard.

The Streamlit pages are thin: they call `StateAPI` methods, which:
    1. Read raw artifacts from `.workflow/` (state.yaml, journal/*.jsonl,
       metrics.sqlite, hitl/pending/*.json).
    2. Project them into typed dataclass / pydantic view models.
    3. Never mutate. (HITL resolution writes go through
       `engine.hitl_resolver.HitlResolver.resolve` directly, not here.)

This module is the unit-testable seam between the dashboard process and
the SOT layer. Streamlit code that does `from engine.dashboard.state_api
import StateAPI` is the only filesystem reader; everything else uses the
view models.
"""

from __future__ import annotations

import json
import sqlite3
from dataclasses import dataclass, field
from datetime import UTC, date, datetime, timedelta
from pathlib import Path
from typing import Any

import yaml

from engine.state_manager import StateManager


@dataclass(frozen=True)
class WorkflowStateView:
    """Compact projection of `state.yaml` for the Home banner."""

    workflow_id: str | None
    workflow_kind: str | None
    current_phase: str | None
    current_task: str | None
    current_state: str | None
    trust_level: str | None
    kill_switch_state: str
    hitl_pending: str | None
    last_transition_at: str | None


@dataclass(frozen=True)
class HitlCard:
    """One row in the HITL Queue page."""

    request_id: str
    created_at: float
    timeout_seconds: float
    age_seconds: float
    timeout_remaining_seconds: float
    payload: dict[str, Any]


@dataclass(frozen=True)
class JournalEvent:
    """One line of `journal/{date}.jsonl`."""

    ts: str
    event: str
    payload: dict[str, Any]


@dataclass(frozen=True)
class JournalTail:
    """Recent journal entries, newest first."""

    events: list[JournalEvent] = field(default_factory=list)


@dataclass(frozen=True)
class BrokerCircuitView:
    """Per-broker circuit state row."""

    broker: str
    state: str  # "CLOSED" | "HALF_OPEN" | "OPEN"
    transitioned_at: float
    reason: str | None
    failed_calls_5m: int
    total_calls_5m: int


@dataclass(frozen=True)
class PnLSummary:
    """Daily PnL summary tile."""

    date: str
    realized_pnl: float
    unrealized_pnl: float
    total_pnl: float
    daily_cap_pct: float
    daily_loss_remaining: float
    kill_switch_armed: bool


@dataclass(frozen=True)
class PositionRow:
    """One row in the Positions page."""

    ticker: str
    market: str
    quantity: float
    avg_cost: float
    current_price: float | None
    unrealized_pnl: float | None
    paper: bool


@dataclass(frozen=True)
class DashboardSnapshot:
    """Composite snapshot used by the Home page on a single poll."""

    state: WorkflowStateView
    pnl: PnLSummary | None
    pending_hitl: list[HitlCard]
    journal_tail: JournalTail
    broker_circuits: list[BrokerCircuitView]
    refreshed_at: str


class StateAPI:
    """Builds view models from `.workflow/`.

    Args:
        project_root: Project root containing `.workflow/`.
        daily_cap_pct: User-configured daily PnL cap (default -2%).
    """

    def __init__(
        self,
        project_root: Path,
        *,
        daily_cap_pct: float = -0.02,
    ) -> None:
        self.project_root = project_root
        self.workflow_dir = project_root / ".workflow"
        self.daily_cap_pct = daily_cap_pct
        # Build StateManager but do NOT pass transitions_path: this is a
        # read-only consumer and must never validate a transition.
        self._state_manager = StateManager(self.workflow_dir / "state.yaml")

    # ------------------------------------------------------------------ state

    def workflow_state(self) -> WorkflowStateView:
        raw = self._state_manager.read()
        return WorkflowStateView(
            workflow_id=raw.get("workflow_id"),
            workflow_kind=raw.get("workflow_kind"),
            current_phase=raw.get("current_phase"),
            current_task=raw.get("current_task"),
            current_state=raw.get("current_state"),
            trust_level=raw.get("trust_level"),
            kill_switch_state=str(raw.get("kill_switch_state", "ARMED")),
            hitl_pending=raw.get("hitl_pending"),
            last_transition_at=raw.get("last_transition_at"),
        )

    # ------------------------------------------------------------------- HITL

    def pending_hitl_cards(self) -> list[HitlCard]:
        pending_dir = self.workflow_dir / "hitl" / "pending"
        if not pending_dir.is_dir():
            return []
        now = datetime.now(UTC).timestamp()
        cards: list[HitlCard] = []
        for p in sorted(pending_dir.glob("*.json")):
            try:
                body = json.loads(p.read_text(encoding="utf-8"))
            except (OSError, json.JSONDecodeError):
                continue
            created_at = float(body.get("created_at", now))
            timeout = float(body.get("timeout_seconds", 600.0))
            age = max(0.0, now - created_at)
            cards.append(
                HitlCard(
                    request_id=str(body.get("request_id", p.stem)),
                    created_at=created_at,
                    timeout_seconds=timeout,
                    age_seconds=age,
                    timeout_remaining_seconds=max(0.0, timeout - age),
                    payload=dict(body.get("payload", {})),
                )
            )
        # Older first (urgency ordering: closest to timeout first).
        cards.sort(key=lambda c: c.timeout_remaining_seconds)
        return cards

    # ---------------------------------------------------------------- journal

    def journal_tail(
        self,
        *,
        limit: int = 50,
        on_date: date | None = None,
    ) -> JournalTail:
        day = on_date or datetime.now(UTC).date()
        path = self.workflow_dir / "journal" / f"{day.isoformat()}.jsonl"
        if not path.exists():
            return JournalTail(events=[])
        lines = path.read_text(encoding="utf-8").splitlines()
        events: list[JournalEvent] = []
        for line in reversed(lines):  # newest first
            line = line.strip()
            if not line:
                continue
            try:
                obj = json.loads(line)
            except json.JSONDecodeError:
                continue
            events.append(
                JournalEvent(
                    ts=str(obj.get("ts", "")),
                    event=str(obj.get("event", "")),
                    payload={k: v for k, v in obj.items() if k not in ("ts", "event")},
                )
            )
            if len(events) >= limit:
                break
        return JournalTail(events=events)

    # ------------------------------------------------------------ broker tiles

    def broker_circuits(
        self,
        *,
        brokers: tuple[str, ...] = ("kis", "alpaca", "ibkr", "kiwoom", "ls"),
        window_seconds: float = 300.0,
    ) -> list[BrokerCircuitView]:
        db = self.workflow_dir / "metrics.sqlite"
        if not db.exists():
            return []
        conn = sqlite3.connect(str(db))
        rows: list[BrokerCircuitView] = []
        try:
            conn.execute("PRAGMA busy_timeout = 2000;")
            cutoff = datetime.now(UTC).timestamp() - window_seconds
            for broker in brokers:
                state, transitioned_at, reason = self._read_circuit_state(conn, broker)
                failed, total = self._read_call_counts(conn, broker, cutoff)
                rows.append(
                    BrokerCircuitView(
                        broker=broker,
                        state=state,
                        transitioned_at=transitioned_at,
                        reason=reason,
                        failed_calls_5m=failed,
                        total_calls_5m=total,
                    )
                )
        finally:
            conn.close()
        return rows

    @staticmethod
    def _read_circuit_state(
        conn: sqlite3.Connection, broker: str
    ) -> tuple[str, float, str | None]:
        try:
            row = conn.execute(
                "SELECT state, transitioned_at, reason "
                "FROM circuit_state WHERE broker = ?",
                (broker,),
            ).fetchone()
        except sqlite3.OperationalError:
            return ("CLOSED", 0.0, None)
        if row is None:
            return ("CLOSED", 0.0, None)
        return (str(row[0]), float(row[1]), row[2])

    @staticmethod
    def _read_call_counts(
        conn: sqlite3.Connection, broker: str, cutoff: float
    ) -> tuple[int, int]:
        try:
            row = conn.execute(
                "SELECT COUNT(*), COALESCE(SUM(failed), 0) "
                "FROM broker_calls WHERE broker = ? AND ts >= ?",
                (broker, cutoff),
            ).fetchone()
        except sqlite3.OperationalError:
            return (0, 0)
        total = int(row[0] or 0)
        failed = int(row[1] or 0)
        return (failed, total)

    # -------------------------------------------------------------------- PnL

    def pnl_summary(self) -> PnLSummary | None:
        """Read today's cost / journal events to build a simple PnL tile.

        The full PnL aggregation lives in `cost-tracker` / `metric-updater`
        agents (Phase 4); this method projects whatever they have already
        written into the dashboard tile shape. If no data is available,
        returns None.
        """
        db = self.workflow_dir / "metrics.sqlite"
        if not db.exists():
            return None
        today = datetime.now(UTC).date()
        conn = sqlite3.connect(str(db))
        try:
            try:
                row = conn.execute(
                    "SELECT realized_pnl, unrealized_pnl FROM daily_pnl "
                    "WHERE date = ? LIMIT 1",
                    (today.isoformat(),),
                ).fetchone()
            except sqlite3.OperationalError:
                return None
        finally:
            conn.close()
        if row is None:
            return None
        realized = float(row[0] or 0.0)
        unrealized = float(row[1] or 0.0)
        total = realized + unrealized
        # daily_cap_pct < 0 (loss cap). remaining = cap_value - total (if positive,
        # we still have headroom; if negative, we've breached).
        capital = 1.0  # we model as ratio; absolute capital lives in user settings.
        cap_value = capital * self.daily_cap_pct
        # daily_loss_remaining: how much more loss we can take before hitting cap.
        # remaining = total - cap_value when both are normalized to ratios.
        remaining = total - cap_value
        state = self.workflow_state()
        return PnLSummary(
            date=today.isoformat(),
            realized_pnl=realized,
            unrealized_pnl=unrealized,
            total_pnl=total,
            daily_cap_pct=self.daily_cap_pct,
            daily_loss_remaining=remaining,
            kill_switch_armed=state.kill_switch_state == "ARMED",
        )

    # ---------------------------------------------------------------- positions

    def positions(self) -> list[PositionRow]:
        """Read positions snapshot from outputs/positions-*.yaml.

        The most recent file wins. Optional artifact — if absent, returns [].
        """
        out_dir = self.project_root / "outputs"
        if not out_dir.is_dir():
            return []
        candidates = sorted(out_dir.glob("positions-*.yaml"))
        if not candidates:
            return []
        latest = candidates[-1]
        try:
            data = yaml.safe_load(latest.read_text(encoding="utf-8"))
        except (OSError, yaml.YAMLError):
            return []
        rows: list[PositionRow] = []
        for item in data.get("positions", []) if isinstance(data, dict) else []:
            if not isinstance(item, dict):
                continue
            rows.append(
                PositionRow(
                    ticker=str(item.get("ticker", "")),
                    market=str(item.get("market", "")),
                    quantity=float(item.get("quantity", 0)),
                    avg_cost=float(item.get("avg_cost", 0)),
                    current_price=(
                        float(item["current_price"])
                        if item.get("current_price") is not None
                        else None
                    ),
                    unrealized_pnl=(
                        float(item["unrealized_pnl"])
                        if item.get("unrealized_pnl") is not None
                        else None
                    ),
                    paper=bool(item.get("paper", False)),
                )
            )
        return rows

    # ------------------------------------------------------------------ snapshot

    def snapshot(self) -> DashboardSnapshot:
        """Compose the Home-page snapshot in one call."""
        return DashboardSnapshot(
            state=self.workflow_state(),
            pnl=self.pnl_summary(),
            pending_hitl=self.pending_hitl_cards(),
            journal_tail=self.journal_tail(limit=20),
            broker_circuits=self.broker_circuits(),
            refreshed_at=datetime.now(UTC).isoformat(timespec="seconds"),
        )

    # ----------------------------------------------------------------- helpers

    def historical_journal(self, *, days: int = 7) -> list[JournalEvent]:
        """Combine the last `days` journal files into a single list."""
        today = datetime.now(UTC).date()
        events: list[JournalEvent] = []
        for offset in range(days):
            day = today - timedelta(days=offset)
            tail = self.journal_tail(limit=100_000, on_date=day)
            events.extend(tail.events)
        return events
