"""Risk sizer (F-2 analysis layer).

Converts thesis picks into sized, HITL-pending order proposals — fully
deterministic arithmetic, no LLM. Three sizing methods are supported
(fixed-fractional, Kelly, volatility-target) and four caps are enforced in
order of severity:

1. Per-position concentration cap (and the 25% Kelly hard bound).
2. Daily-loss cap — cumulative worst-case loss may not exhaust the budget.
3. Same-sector aggregate cap (30%) — a breaching pick is dropped.

Every order is ``hitl_required: true``: placing a new order is one of the
three HITL absolutes and is never auto-approved regardless of blast radius.
"""

from __future__ import annotations

import math
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field
from pathlib import Path

import yaml  # type: ignore[import-untyped]

from engine.analysis._base import AnalysisError, write_yaml
from engine.analysis.thesis import ThesisResult

#: Supported sizing methods.
SIZING_METHODS = ("fixed_fractional", "kelly", "vol_target")
#: Kelly hard bound — never allocate more than 25% to one position.
KELLY_CAP = 0.25
#: Same-sector aggregate position cap (fraction of capital).
SECTOR_CAP = 0.30


# --------------------------------------------------------------------------
# Inputs + configuration
# --------------------------------------------------------------------------


@dataclass(frozen=True)
class SizingInput:
    """One pick to be sized."""

    ticker: str
    name: str
    entry: float
    stop: float
    target: float
    confidence: float
    sector: str | None = None


@dataclass(frozen=True)
class SizingConfig:
    """Sizing parameters.

    Attributes:
        method: One of :data:`SIZING_METHODS`.
        risk_pct: Per-trade risk fraction for ``fixed_fractional``.
        portfolio_risk_pct: Total risk budget split across picks for
            ``vol_target``.
    """

    method: str = "fixed_fractional"
    risk_pct: float = 0.01
    portfolio_risk_pct: float = 0.03

    def __post_init__(self) -> None:
        if self.method not in SIZING_METHODS:
            raise ValueError(f"unknown sizing method: {self.method!r}")


# --------------------------------------------------------------------------
# Results
# --------------------------------------------------------------------------


@dataclass
class Order:
    """One sized, HITL-pending order proposal."""

    ticker: str
    name: str
    side: str
    quantity: int
    limit_price: float
    stop_loss_price: float
    take_profit_price: float
    estimated_pnl_impact: float
    daily_loss_remaining_after: float
    position_value: float
    br: int
    hitl_required: bool
    notes: list[str] = field(default_factory=list)

    def to_document(self) -> dict[str, object]:
        """Render the order as a spec ``orders[]`` entry."""
        return {
            "ticker": self.ticker,
            "name": self.name,
            "side": self.side,
            "quantity": self.quantity,
            "limit_price": round(self.limit_price, 4),
            "stop_loss_price": round(self.stop_loss_price, 4),
            "take_profit_price": round(self.take_profit_price, 4),
            "estimated_pnl_impact": round(self.estimated_pnl_impact, 2),
            "daily_loss_remaining_after": round(self.daily_loss_remaining_after, 6),
            "position_value": round(self.position_value, 2),
            "br": self.br,
            "hitl_required": self.hitl_required,
            "notes": self.notes,
        }


@dataclass
class OrderResult:
    """The full set of sized orders for one market."""

    date: str
    market: str
    capital: float
    sizing_method: str
    daily_loss_cap_pct: float
    orders: list[Order]
    dropped: list[dict[str, str]]

    def to_document(self) -> dict[str, object]:
        """Render the spec ``orders-{market}-{date}.yaml`` document."""
        total_risk = sum(-o.estimated_pnl_impact for o in self.orders)
        return {
            "date": self.date,
            "market": self.market,
            "capital": self.capital,
            "sizing_method": self.sizing_method,
            "daily_loss_cap_pct": self.daily_loss_cap_pct,
            "order_count": len(self.orders),
            "total_risk_pct": round(total_risk / self.capital, 6) if self.capital else 0.0,
            "hitl_required": True,
            "orders": [o.to_document() for o in self.orders],
            "dropped": self.dropped,
        }


# --------------------------------------------------------------------------
# Conversion
# --------------------------------------------------------------------------


def from_thesis(
    thesis: ThesisResult,
    sectors: Mapping[str, str] | None = None,
) -> list[SizingInput]:
    """Build sizing inputs from a :class:`ThesisResult`.

    Only ``BUY`` picks are carried forward (the sizer is long-side).
    """
    sector_map = sectors or {}
    inputs: list[SizingInput] = []
    for pick in thesis.picks:
        if pick.direction != "BUY":
            continue
        inputs.append(
            SizingInput(
                ticker=pick.ticker,
                name=pick.name,
                entry=pick.last_close,
                stop=pick.stop_loss,
                target=pick.target_price,
                confidence=pick.confidence,
                sector=sector_map.get(pick.ticker),
            )
        )
    return inputs


# --------------------------------------------------------------------------
# Sizer
# --------------------------------------------------------------------------


class RiskSizer:
    """Sizes thesis picks into capped, HITL-pending orders."""

    def __init__(self, config: SizingConfig | None = None) -> None:
        self.config = config or SizingConfig()

    def size(
        self,
        inputs: Sequence[SizingInput],
        *,
        market: str,
        date: str,
        capital: float,
        daily_loss_cap_pct: float = -2.0,
        concentration_cap_pct: float = 0.20,
        br: int = 3,
    ) -> OrderResult:
        """Size ``inputs`` into orders under all four caps.

        Args:
            inputs: Picks to size.
            market: ``"kr"`` or ``"us"``.
            date: Trading date (for the output filename / document).
            capital: Account capital in the market's currency.
            daily_loss_cap_pct: Max daily loss as a negative percent.
            concentration_cap_pct: Max single-position fraction of capital.
            br: Blast-radius level recorded on each order.

        Raises:
            AnalysisError: If ``capital`` is not positive.
        """
        if capital <= 0:
            raise AnalysisError(
                "capital must be positive to size orders",
                context={"capital": capital},
            )
        loss_budget = capital * abs(daily_loss_cap_pct) / 100.0
        position_cap_value = capital * min(concentration_cap_pct, KELLY_CAP)

        ordered = sorted(inputs, key=lambda i: (-i.confidence, i.ticker))
        orders: list[Order] = []
        dropped: list[dict[str, str]] = []
        cumulative_loss = 0.0
        sector_value: dict[str, float] = {}

        for inp in ordered:
            risk_per_share = inp.entry - inp.stop
            if risk_per_share <= 0 or inp.entry <= 0:
                dropped.append({"ticker": inp.ticker, "reason": "invalid entry/stop"})
                continue

            notes: list[str] = []
            shares = self._raw_shares(inp, capital, len(ordered))

            if shares * inp.entry > position_cap_value:
                shares = math.floor(position_cap_value / inp.entry)
                notes.append("reduced by concentration/Kelly cap")

            worst_loss = risk_per_share * shares
            if cumulative_loss + worst_loss > loss_budget:
                affordable = max(0.0, loss_budget - cumulative_loss)
                shares = math.floor(affordable / risk_per_share)
                notes.append("reduced by daily-loss cap")
                worst_loss = risk_per_share * shares

            if shares <= 0:
                dropped.append(
                    {"ticker": inp.ticker, "reason": "daily-loss budget exhausted"}
                )
                continue

            if inp.sector is not None:
                prospective = sector_value.get(inp.sector, 0.0) + shares * inp.entry
                if prospective > capital * SECTOR_CAP:
                    dropped.append(
                        {
                            "ticker": inp.ticker,
                            "reason": f"sector '{inp.sector}' correlation cap (>30%)",
                        }
                    )
                    continue
                sector_value[inp.sector] = prospective

            cumulative_loss += worst_loss
            orders.append(
                Order(
                    ticker=inp.ticker,
                    name=inp.name,
                    side="BUY",
                    quantity=shares,
                    limit_price=inp.entry,
                    stop_loss_price=inp.stop,
                    take_profit_price=inp.target,
                    estimated_pnl_impact=-worst_loss,
                    daily_loss_remaining_after=(loss_budget - cumulative_loss) / capital,
                    position_value=shares * inp.entry,
                    br=br,
                    hitl_required=True,  # new order — an HITL absolute
                    notes=notes,
                )
            )
        return OrderResult(
            date=date,
            market=market,
            capital=capital,
            sizing_method=self.config.method,
            daily_loss_cap_pct=daily_loss_cap_pct,
            orders=orders,
            dropped=dropped,
        )

    def run(
        self,
        thesis_path: Path,
        output_dir: Path,
        *,
        capital: float,
        daily_loss_cap_pct: float = -2.0,
        concentration_cap_pct: float = 0.20,
        br: int = 3,
        sectors: Mapping[str, str] | None = None,
    ) -> Path:
        """Read a thesis YAML and write ``orders-{market}-{date}.yaml``.

        Returns:
            The path of the written orders YAML.
        """
        doc = yaml.safe_load(thesis_path.read_text(encoding="utf-8"))
        market = str(doc.get("market", "unknown"))
        date = str(doc.get("date", "unknown"))
        sector_map = sectors or {}
        inputs = [
            SizingInput(
                ticker=str(p["ticker"]),
                name=str(p.get("name", p["ticker"])),
                entry=float(p["last_close"]),
                stop=float(p["stop_loss"]),
                target=float(p["target_price"]),
                confidence=float(p.get("confidence", 0.0)),
                sector=sector_map.get(str(p["ticker"])),
            )
            for p in doc.get("picks", [])
            if p.get("direction", "BUY") == "BUY"
        ]
        result = self.size(
            inputs,
            market=market,
            date=date,
            capital=capital,
            daily_loss_cap_pct=daily_loss_cap_pct,
            concentration_cap_pct=concentration_cap_pct,
            br=br,
        )
        return write_yaml(
            result.to_document(), output_dir / f"orders-{market}-{date}.yaml"
        )

    # ------------------------------------------------------------ internals

    def _raw_shares(self, inp: SizingInput, capital: float, pick_count: int) -> int:
        """Compute the pre-cap share count for the configured method."""
        risk_per_share = inp.entry - inp.stop
        if self.config.method == "fixed_fractional":
            budget = capital * self.config.risk_pct
            return math.floor(budget / risk_per_share)
        if self.config.method == "vol_target":
            budget = capital * self.config.portfolio_risk_pct / max(1, pick_count)
            return math.floor(budget / risk_per_share)
        # kelly
        return self._kelly_shares(inp, capital)

    @staticmethod
    def _kelly_shares(inp: SizingInput, capital: float) -> int:
        """Kelly-fraction share count, bounded by :data:`KELLY_CAP`."""
        reward = inp.target - inp.entry
        risk = inp.entry - inp.stop
        if reward <= 0 or risk <= 0:
            return 0
        ratio = reward / risk
        win_prob = min(0.99, max(0.01, inp.confidence))
        fraction = win_prob - (1.0 - win_prob) / ratio
        fraction = min(KELLY_CAP, max(0.0, fraction))
        return math.floor(capital * fraction / inp.entry)
