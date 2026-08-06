"""The master switch — LEARNINGS.md §1.

Ignoring this is the single most expensive mistake in the source material: Kullamagi
lost ~$60M from Nov 2021 to mid-2022 trading breakouts and EPs into a downtrend against
his own rule. "If I had just followed my 10/20-day moving average rule, I would have
avoided 90% of my losses."

Asymmetry that makes the three-setup system robust: this gates breakouts and EPs ONLY.
Parabolic shorts are regime-agnostic — "it doesn't matter what kind of market you are
in; you just focus on the stock." The bear market has a setup too.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date

import pandas as pd

from .indicators import sma

#: The setups this gate covers. Parabolics are absent deliberately — §1 makes them
#: regime-agnostic ("it doesn't matter what kind of market you are in; you just focus on
#: the stock"), which is what gives the bear market a setup too. Both the runner and the
#: renderer read this, so the two can never disagree about what an override applies to.
#: `ep_pending` is included: a name reporting after tonight's close is still a prospective
#: LONG, so surfacing it during a RED regime is the same act the gate exists to stop —
#: even though its gap does not exist yet.
GATED_SETUPS = ("breakout", "ep", "ep_pending")


@dataclass
class Regime:
    state: str  # "GREEN" | "AMBER" | "RED"
    index: str
    ma_fast: float | None
    ma_slow: float | None
    fast_rising: bool
    slow_rising: bool
    asof: str
    detail: str

    @property
    def longs_allowed(self) -> bool:
        """GREEN only. AMBER means no NEW longs (existing positions run on their trails)."""
        return self.state == "GREEN"

    @property
    def shorts_allowed(self) -> bool:
        return True  # §1 — always

    def banner(self) -> str:
        icon = {"GREEN": "🟢", "AMBER": "🟡", "RED": "🔴"}[self.state]
        return f"{icon} REGIME {self.state} — {self.detail}"

    def as_dict(self) -> dict:
        return {
            "state": self.state, "index": self.index,
            "ma_fast": round(self.ma_fast, 2) if self.ma_fast else None,
            "ma_slow": round(self.ma_slow, 2) if self.ma_slow else None,
            "fast_rising": self.fast_rising, "slow_rising": self.slow_rising,
            "longs_allowed": self.longs_allowed, "asof": self.asof,
            "detail": self.detail,
        }


def assess(bars: pd.DataFrame, cfg: dict, asof: date | None = None) -> Regime:
    r = cfg["regime"]
    nf, ns, lb = r["ma_fast"], r["ma_slow"], r["slope_lookback"]
    idx = r["index"]

    if bars is None or len(bars) < ns + lb + 1:
        return Regime("RED", idx, None, None, False, False,
                      str(asof or ""), "insufficient index history — failing safe to RED")

    f, s = sma(bars["Close"], nf), sma(bars["Close"], ns)
    fv, sv = float(f.iloc[-1]), float(s.iloc[-1])
    f_rising = fv > float(f.iloc[-1 - lb])
    s_rising = sv > float(s.iloc[-1 - lb])
    stamp = str(bars.index[-1].date()) if hasattr(bars.index[-1], "date") else str(asof or "")

    if fv < sv:
        return Regime("RED", idx, fv, sv, f_rising, s_rising, stamp,
                      f"{nf}-day ({fv:.2f}) BELOW {ns}-day ({sv:.2f}) — "
                      "no new longs. Parabolic shorts still live (§1)")

    if f_rising and s_rising:
        return Regime("GREEN", idx, fv, sv, f_rising, s_rising, stamp,
                      f"{nf}-day ({fv:.2f}) above {ns}-day ({sv:.2f}), both rising — "
                      "breakouts and EPs live")

    return Regime("AMBER", idx, fv, sv, f_rising, s_rising, stamp,
                  f"{nf}-day above {ns}-day but {nf}-day flattening/falling — "
                  "no NEW longs, no adds, come off margin (§5.4)")


# `fetch_and_assess(provider, cfg, asof)` used to live here and is deliberately gone.
#
# It fetched the index through the ordinary bar cache, which meant the §1 gate — the
# master switch — could silently be days old. On 2026-08-04 it reported a regime computed
# from 2026-07-31 bars, printed a confident banner, and that stamp in the JSON was the only
# trace anywhere that the whole run was stale (TRAD-1).
#
# Callers now pass a frame from `cli._reference_frame`, which is fetched WITHOUT the cache
# and does double duty as the trading calendar. Reinstating a cache-backed convenience
# wrapper here would quietly restore the bug.
