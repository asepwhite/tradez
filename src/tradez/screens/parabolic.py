"""Parabolic short and long — LEARNINGS.md §4.

The only regime-agnostic setup: "it doesn't matter what kind of market you are in; you
just focus on the stock." That is why this screen still runs when the regime is RED.

The single most important rule here is the day count. "I never go short on day one, no
matter how much the stock is up. I've seen stocks go up 1,000% in one day. I rarely
short on day two." So `consecutive_up_days` is EMITTED, not merely tested — the guard
has to be visible in the report.

Every short carries the §4.7 warnings. Free data cannot see borrow cost, borrow
availability, forced buy-ins or SSR state, and halts make the high-of-day stop an
intention rather than a guarantee (the Kodak episode cost $1.5M with the stop in place).
"""

from __future__ import annotations

import pandas as pd

from ..candidates import Candidate
from ..criteria import Assessment, Criterion
from ..indicators import (
    adr_pct,
    consecutive_up_days,
    dist_from_ma,
    drop_from_peak,
    run_gain,
    sma,
)
from ..sizing import estimate

_SHORT_WARNINGS = [
    "§4.7 borrow: cost and availability UNCHECKED — free data cannot see it. Verify before shorting",
    "§4.7 halts: the high-of-day stop is an INTENTION, not a guarantee. Kodak halted, "
    "partially filled, halted again — $1.5M",
    "§4.7 SSR: after a 10% break below the prior close, short sales need an uptick — "
    "this bites on adds and next-day re-entries, not the first entry",
    "§4.7 size: HALF the normal risk budget — this is 'by far the riskiest setup'",
]


def screen_short(ticker: str, df: pd.DataFrame, cap: float | None, cfg: dict, asof: str):
    s = cfg["parabolic"]["short"]
    a = Assessment()

    # ---- The day count IS the never-short-day-1 rule (HARD) -------------------
    days = consecutive_up_days(df)
    ok_days = days >= s["min_consecutive_up_days"]
    a.add(Criterion(
        "consecutive_up_days", ok_days, "Consecutive up days", value=days,
        threshold=s["min_consecutive_up_days"], unit="int", hard=True,
        detail=("NEVER short day 1, rarely day 2 — wait for day 3-4 (§4.1)"
                if not ok_days else "day 3+ — eligible per §4.1"),
    ))

    # ---- Gain over the run (HARD), threshold depends on cap ------------------
    is_small = cap is not None and cap <= s["smallcap_max_cap"]
    need = s["min_gain_smallcap"] if is_small else s["min_gain_largecap"]
    gain = run_gain(df, max(days, s["min_consecutive_up_days"]))
    a.add(Criterion(
        "run_gain", gain is not None and gain >= need, "Run gain", value=gain,
        threshold=need, unit="pct", hard=True,
        detail=f"{'small' if is_small else 'larger'}-cap threshold"
               + (f", cap {cap / 1e9:.2f}B" if cap else ", cap unknown"),
    ))

    # ---- Extension: how stretched the rubber band is (soft) -----------------
    ext = dist_from_ma(df, 20)
    a.add(Criterion(
        "ext_from_ma20", ext is not None and ext >= s["min_ext_from_ma20"],
        "Extension above 20-day", value=ext, threshold=s["min_ext_from_ma20"],
        unit="pct", weight=2.0,
        detail="§4.1 'stocks as rubber bands' — the 10/20 MA is where these bounce",
    ))

    ext10 = dist_from_ma(df, 10)
    a.add(Criterion("ext_from_ma10", ext10 is not None and ext10 >= s["min_ext_from_ma20"] / 2,
                    "Extension above 10-day", value=ext10, unit="pct", weight=1.0))

    a.add(Criterion("is_smallcap", is_small, "Small cap", value=cap, unit="musd", weight=1.0,
                    detail="only small caps get super extended (§4.1)"))

    if not a.eligible:
        return None

    price = float(df["Close"].iloc[-1])
    adr = adr_pct(df)
    size = estimate(price, adr, cfg, risk_multiplier=s["risk_budget_multiplier"])

    levels = {"last_close": round(price, 2),
              "prior_day_high": round(float(df["High"].iloc[-1]), 2),
              "prior_day_low": round(float(df["Low"].iloc[-1]), 2)}
    for n in (10, 20):
        m = sma(df["Close"], n)
        if not m.isna().all():
            levels[f"ma{n}"] = round(float(m.iloc[-1]), 2)
    levels |= size.as_dict()
    levels["ma_note"] = (
        "the 10/20-day MA is where these historically bounce (§4.4) — shown as a measure "
        "of extension, not as a target price"
    )

    for w in _SHORT_WARNINGS:
        a.flag(w)

    return Candidate(ticker=ticker, setup="parabolic_short", asof=asof, score=a.score,
                     why=a.why, flags=a.flags, metrics=a.metrics, key_levels=levels)


def screen_long(ticker: str, df: pd.DataFrame, cfg: dict, asof: str):
    """§4.5 — the snapback. 'Any time a successful parabolic short goes down 50-60%+ in a
    few days, that's the premise for the long setup.' Not very common."""
    lc = cfg["parabolic"]["long"]
    a = Assessment()

    dp = drop_from_peak(df, lc["peak_lookback_days"])
    if dp is None:
        return None
    drop, bars_since = dp

    a.add(Criterion(
        "drop_from_peak", drop <= -lc["min_drop_from_peak"], "Drop from recent peak",
        value=drop, threshold=-lc["min_drop_from_peak"], unit="pct", hard=True,
        detail=f"peak was {bars_since} bars ago",
    ))
    a.add(Criterion("bars_since_peak", bars_since <= lc["peak_lookback_days"],
                    "Speed of the break", value=bars_since, unit="int", weight=2.0,
                    detail="'in a few days' — a slow bleed is not this setup"))

    prior = run_gain(df.iloc[: len(df) - bars_since], 20) if bars_since else None
    a.add(Criterion("prior_parabolic_gain", prior is not None and prior >= 1.0,
                    "Was it parabolic first", value=prior, threshold=1.0, unit="pct",
                    weight=2.0, detail="the premise is a successful parabolic short"))

    if not a.eligible:
        return None

    price = float(df["Close"].iloc[-1])
    adr = adr_pct(df)
    levels = {"last_close": round(price, 2),
              "prior_day_high": round(float(df["High"].iloc[-1]), 2)}
    levels |= estimate(price, adr, cfg).as_dict()

    a.flag("§4.5 these can bounce 50-100% in a few days, but the setup is 'not very common' — "
           "expect few and treat marginal ones as noise")
    return Candidate(ticker=ticker, setup="parabolic_long", asof=asof, score=a.score,
                     why=a.why, flags=a.flags, metrics=a.metrics, key_levels=levels)


def run(bars: dict[str, pd.DataFrame], caps: dict[str, float | None], cfg: dict, asof: str):
    shorts, longs = [], []
    for t, df in bars.items():
        try:
            c = screen_short(t, df, caps.get(t), cfg, asof)
            if c:
                shorts.append(c)
            lg = screen_long(t, df, cfg, asof)
            if lg:
                longs.append(lg)
        except Exception:
            continue
    key = lambda c: c.score  # noqa: E731
    return sorted(shorts, key=key, reverse=True), sorted(longs, key=key, reverse=True)
