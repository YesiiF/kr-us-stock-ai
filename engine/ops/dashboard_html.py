"""Nightly HTML dashboard generator (F-4 ops layer).

Renders a single static HTML page from the journal and ``metrics.sqlite``.

Charts are pure-Python inline SVG sparklines rather than embedded
matplotlib PNGs (the spec's suggestion): inline SVG is deterministic
(no font/backend version drift), dependency-free, smaller, and needs no
render-time backend — all of which suit a static ``< 5MB`` report and the
layer's reproducibility requirement. ``jinja2`` is likewise avoided; the
page is assembled with plain Python string templating.
"""

from __future__ import annotations

import html
import sqlite3
from collections.abc import Sequence
from dataclasses import dataclass, field
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from engine.ops._base import read_journal_events

#: Hard ceiling on the rendered page size (spec constraint).
MAX_HTML_BYTES = 5 * 1024 * 1024


@dataclass
class DashboardData:
    """The view model for one nightly dashboard."""

    date: str
    pnl: dict[str, float] | None = None
    pnl_trend: list[float] = field(default_factory=list)
    drawdown_curve: list[float] = field(default_factory=list)
    positions: list[dict[str, Any]] = field(default_factory=list)
    schema_rate_trend: list[float] = field(default_factory=list)
    hitl_timeline: list[dict[str, Any]] = field(default_factory=list)
    top_cost_tasks: list[dict[str, Any]] = field(default_factory=list)
    replay_summary: dict[str, Any] | None = None


# --------------------------------------------------------------------------
# SVG sparkline
# --------------------------------------------------------------------------


def sparkline(values: Sequence[float], *, width: int = 240, height: int = 48) -> str:
    """Return an inline SVG sparkline for ``values``.

    An empty or single-point series renders a placeholder rather than a
    degenerate polyline.
    """
    if len(values) < 2:
        return f'<svg width="{width}" height="{height}"><text x="4" y="28" ' \
               f'fill="#888" font-size="12">no data</text></svg>'
    lo, hi = min(values), max(values)
    span = hi - lo or 1.0
    step = width / (len(values) - 1)
    points = " ".join(
        f"{i * step:.1f},{height - (v - lo) / span * (height - 4) - 2:.1f}"
        for i, v in enumerate(values)
    )
    return (
        f'<svg width="{width}" height="{height}" viewBox="0 0 {width} {height}">'
        f'<polyline fill="none" stroke="#4a90d9" stroke-width="2" points="{points}"/>'
        f"</svg>"
    )


# --------------------------------------------------------------------------
# Generator
# --------------------------------------------------------------------------


class DashboardHtmlGenerator:
    """Renders the nightly dashboard HTML page."""

    def generate(self, data: DashboardData) -> str:
        """Render ``data`` into a complete static HTML document."""
        sections = "\n".join(
            (
                self._pnl_section(data),
                self._drawdown_section(data),
                self._positions_section(data),
                self._schema_section(data),
                self._hitl_section(data),
                self._cost_section(data),
                self._replay_section(data),
            )
        )
        return (
            "<!doctype html>\n<html lang=\"en\">\n<head>\n"
            '<meta charset="utf-8"/>\n'
            f"<title>Nightly Dashboard {html.escape(data.date)}</title>\n"
            f"<style>{_CSS}</style>\n</head>\n<body>\n"
            f"<h1>Nightly Dashboard — {html.escape(data.date)}</h1>\n"
            f"{sections}\n"
            f'<footer>generated {datetime.now(UTC).isoformat()} · static, no remote calls</footer>\n'
            "</body>\n</html>\n"
        )

    def run(
        self,
        journal_dir: Path,
        metrics_db: Path,
        output_dir: Path,
        *,
        date: str,
    ) -> Path:
        """Assemble dashboard data from artifacts and write the HTML page.

        Raises:
            OpsError: If the rendered page exceeds :data:`MAX_HTML_BYTES`.
        """
        from engine.ops._base import OpsError

        data = DashboardData(date=date)
        data.pnl, data.pnl_trend, data.drawdown_curve = _read_pnl(metrics_db)
        data.hitl_timeline = _read_hitl_timeline(journal_dir)
        data.top_cost_tasks = _read_cost_tasks(metrics_db)
        rendered = self.generate(data)
        encoded = rendered.encode("utf-8")
        if len(encoded) > MAX_HTML_BYTES:
            raise OpsError(
                f"rendered dashboard {len(encoded)}B exceeds {MAX_HTML_BYTES}B limit"
            )
        output_dir.mkdir(parents=True, exist_ok=True)
        path = output_dir / f"dashboard-{date}.html"
        path.write_bytes(encoded)
        return path

    # ------------------------------------------------------------ sections

    def _pnl_section(self, data: DashboardData) -> str:
        if data.pnl is None:
            body = '<p class="muted">no PnL data</p>'
        else:
            body = (
                f'<div class="stat">realized '
                f'<b>{data.pnl["realized"]:+.2f}</b></div>'
                f'<div class="stat">unrealized '
                f'<b>{data.pnl["unrealized"]:+.2f}</b></div>'
                f'<div class="stat">total <b>{data.pnl["total"]:+.2f}</b></div>'
                f"{sparkline(data.pnl_trend)}"
            )
        return _card("Daily PnL", body)

    def _drawdown_section(self, data: DashboardData) -> str:
        return _card("Drawdown Curve", sparkline(data.drawdown_curve))

    def _positions_section(self, data: DashboardData) -> str:
        if not data.positions:
            return _card("Open Positions", '<p class="muted">no open positions</p>')
        rows = "".join(
            f"<tr><td>{html.escape(str(p.get('ticker', '')))}</td>"
            f"<td>{html.escape(str(p.get('quantity', '')))}</td></tr>"
            for p in data.positions
        )
        return _card(
            "Open Positions",
            f"<table><tr><th>ticker</th><th>qty</th></tr>{rows}</table>",
        )

    def _schema_section(self, data: DashboardData) -> str:
        return _card("Schema Pass Rate", sparkline(data.schema_rate_trend))

    def _hitl_section(self, data: DashboardData) -> str:
        if not data.hitl_timeline:
            return _card("HITL Timeline", '<p class="muted">no HITL events</p>')
        items = "".join(
            f"<li>{html.escape(str(e.get('ts', '')))} — "
            f"{html.escape(str(e.get('event', '')))}</li>"
            for e in data.hitl_timeline[:50]
        )
        return _card("HITL Timeline", f"<ul>{items}</ul>")

    def _cost_section(self, data: DashboardData) -> str:
        if not data.top_cost_tasks:
            return _card("Top Cost Tasks", '<p class="muted">no cost data</p>')
        rows = "".join(
            f"<tr><td>{html.escape(str(t.get('task', '')))}</td>"
            f"<td>{float(t.get('cost_usd', 0.0)):.2f}</td></tr>"
            for t in data.top_cost_tasks
        )
        return _card(
            "Top Cost Tasks",
            f"<table><tr><th>task</th><th>USD</th></tr>{rows}</table>",
        )

    def _replay_section(self, data: DashboardData) -> str:
        if data.replay_summary is None:
            return _card("Replay Summary", '<p class="muted">no replay this quarter</p>')
        summary = data.replay_summary
        verdict = "PASS" if summary.get("all_pass") else "FAIL"
        return _card(
            "Replay Summary",
            f'<p>quarter {html.escape(str(summary.get("quarter", "")))} — '
            f"<b>{verdict}</b></p>",
        )


# --------------------------------------------------------------------------
# Artifact readers
# --------------------------------------------------------------------------


def _read_pnl(
    metrics_db: Path,
) -> tuple[dict[str, float] | None, list[float], list[float]]:
    """Read recent daily PnL into (today, trend, drawdown-curve)."""
    if not metrics_db.exists():
        return None, [], []
    conn = sqlite3.connect(str(metrics_db))
    try:
        try:
            rows = conn.execute(
                "SELECT date, realized_pnl, unrealized_pnl FROM daily_pnl "
                "ORDER BY date DESC LIMIT 30"
            ).fetchall()
        except sqlite3.OperationalError:
            return None, [], []
    finally:
        conn.close()
    if not rows:
        return None, [], []
    rows = list(reversed(rows))
    trend = [float(r[1]) + float(r[2]) for r in rows]
    last = rows[-1]
    today = {
        "realized": float(last[1]),
        "unrealized": float(last[2]),
        "total": float(last[1]) + float(last[2]),
    }
    cumulative = 0.0
    peak = 0.0
    drawdown: list[float] = []
    for value in trend:
        cumulative += value
        peak = max(peak, cumulative)
        drawdown.append(cumulative - peak)
    return today, trend, drawdown


def _read_hitl_timeline(journal_dir: Path) -> list[dict[str, Any]]:
    """Extract HITL-related events from the journal."""
    events = read_journal_events(journal_dir)
    return [
        {"ts": e.get("ts", ""), "event": e.get("event", "")}
        for e in events
        if "hitl" in str(e.get("event", "")).lower()
    ]


def _read_cost_tasks(metrics_db: Path) -> list[dict[str, Any]]:
    """Read the most expensive recent days from ``daily_cost``."""
    if not metrics_db.exists():
        return []
    conn = sqlite3.connect(str(metrics_db))
    try:
        try:
            rows = conn.execute(
                "SELECT date, total_usd FROM daily_cost ORDER BY total_usd DESC LIMIT 10"
            ).fetchall()
        except sqlite3.OperationalError:
            return []
    finally:
        conn.close()
    return [{"task": f"day {r[0]}", "cost_usd": float(r[1])} for r in rows]


# --------------------------------------------------------------------------
# Templating helpers
# --------------------------------------------------------------------------


def _card(title: str, body: str) -> str:
    """Wrap a section body in a titled card."""
    return f'<section class="card"><h2>{html.escape(title)}</h2>{body}</section>'


_CSS = (
    "body{font-family:system-ui,sans-serif;margin:24px;background:#f5f6f8;color:#1a1a1a}"
    "h1{font-size:20px}h2{font-size:15px;margin:0 0 8px}"
    ".card{background:#fff;border-radius:8px;padding:16px;margin:12px 0;"
    "box-shadow:0 1px 3px rgba(0,0,0,.1)}"
    ".stat{display:inline-block;margin-right:18px;font-size:13px}"
    ".muted{color:#888;font-size:13px}"
    "table{border-collapse:collapse;font-size:13px}"
    "td,th{border:1px solid #ddd;padding:4px 8px;text-align:left}"
    "footer{color:#999;font-size:11px;margin-top:24px}"
)
