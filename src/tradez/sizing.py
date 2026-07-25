"""Position sizing — LEARNINGS.md §5.2.

Deliberately NOT in the agent's hands. This is three lines of arithmetic and a model
that miscounts shares costs real money.

Note what this module does NOT do: it emits no stop price and no target. Stops in this
methodology are intraday-determined (low of the entry day for longs, high of day for
shorts) and are genuinely unknowable the night before. ADR is used here only as the
WIDEST PERMITTED stop, which makes the share figure a conservative floor.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass
class SizeEstimate:
    one_r_usd: float
    adr_pct: float | None
    shares: int | None
    position_usd: float | None
    position_pct: float | None
    capped_by: str | None  # "risk" | "position_limit" | None
    note: str

    def as_dict(self) -> dict:
        return {
            "one_R_usd": round(self.one_r_usd, 2),
            "adr_20_pct": round(self.adr_pct * 100, 2) if self.adr_pct else None,
            "shares_at_adr_width": self.shares,
            "position_usd": round(self.position_usd, 0) if self.position_usd else None,
            "position_pct": round(self.position_pct * 100, 1) if self.position_pct else None,
            "capped_by": self.capped_by,
            "note": self.note,
        }


def estimate(
    price: float,
    adr_pct: float | None,
    cfg: dict,
    risk_multiplier: float = 1.0,
) -> SizeEstimate:
    """Share estimate assuming the stop sits at full ADR width.

    `risk_multiplier` implements §4.7: parabolic shorts get HALF the normal budget,
    because halts make the high-of-day stop an intention rather than a guarantee.
    """
    acct = cfg["account"]
    one_r = acct["size_usd"] * acct["risk_pct"] * risk_multiplier

    if not adr_pct or adr_pct <= 0 or price <= 0:
        return SizeEstimate(
            one_r, adr_pct, None, None, None, None,
            "no ADR available — cannot estimate size",
        )

    risk_per_share = price * adr_pct
    shares = int(one_r // risk_per_share)
    capped = "risk"

    max_pos = acct["size_usd"] * acct["max_position_pct"]
    if shares * price > max_pos:
        shares = int(max_pos // price)
        capped = "position_limit"

    if shares <= 0:
        return SizeEstimate(
            one_r, adr_pct, None, None, None, None,
            "stop wider than risk budget permits at any size",
        )

    pos_usd = shares * price
    note = (
        "assumes stop at full ADR width (widest §2.3 permits) — a conservative floor; "
        "finalise at the trigger from the actual low of day"
    )
    if capped == "position_limit":
        note += f". Capped by the {acct['max_position_pct']:.0%} position limit, so real risk < budget"

    return SizeEstimate(
        one_r, adr_pct, shares, pos_usd, pos_usd / acct["size_usd"], capped, note
    )
