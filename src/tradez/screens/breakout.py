"""Breakout / momentum burst — LEARNINGS.md §2.

Pure function of (bars, asof). No I/O. That is what makes replay a thin wrapper rather
than a refactor.

Structure per §2.1:
  1. Leadership   — top 1-2% of the universe over 21/63/126 days. NOT optional; the
                    pattern alone is worthless. "You want to focus on leading stocks."
  2. Prior impulse— a 30-100%+ move sometime in the last 1-3 months.
  3. Consolidation— tightening range, higher lows, contracting volume, riding a rising
                    10/20 MA.
  4. ADR gate     — §2.3. Note this is a TRADE FILTER, not a stop-placement rule: if the
                    low of day ends up further than ADR below entry you SKIP, you never
                    widen the stop. Here it can only be assessed prospectively.
"""

from __future__ import annotations

import pandas as pd

from ..candidates import Candidate
from ..criteria import Assessment, Criterion
from ..indicators import (
    adr_pct,
    ascending_lows_count,
    atr_contraction,
    dist_from_ma,
    find_consolidation,
    impulse_gain,
    ma_stack_rising,
    ret_over,
    sma,
    volume_contraction,
)
from ..sizing import estimate


def leadership_ranks(bars: dict[str, pd.DataFrame], lookbacks: list[int]) -> dict[str, dict]:
    """Percentile rank of each ticker's return over each lookback.

    Computed across the whole universe at once — this is a sort, not a judgement, and is
    precisely the kind of thing that must never go near an LLM.
    """
    rets: dict[int, dict[str, float]] = {lb: {} for lb in lookbacks}
    for t, df in bars.items():
        for lb in lookbacks:
            r = ret_over(df, lb)
            if r is not None:
                rets[lb][t] = r

    out: dict[str, dict] = {t: {} for t in bars}
    for lb, m in rets.items():
        if not m:
            continue
        s = pd.Series(m).rank(pct=True) * 100.0
        for t, pctile in s.items():
            out[t][lb] = {"ret": m[t], "pctile": float(pctile)}
    return out


def screen_one(
    ticker: str, df: pd.DataFrame, ranks: dict, cfg: dict, asof: str
) -> Candidate | None:
    b = cfg["breakout"]
    lead_cfg, cons_cfg = b["leadership"], b["consolidation"]
    a = Assessment()

    # ---- 1. Leadership (HARD) -------------------------------------------------
    best_lb, best_pctile, best_ret = None, -1.0, None
    for lb in lead_cfg["lookbacks"]:
        r = ranks.get(lb)
        if r and r["pctile"] > best_pctile:
            best_lb, best_pctile, best_ret = lb, r["pctile"], r["ret"]

    need = 100.0 - lead_cfg["top_pct"]
    months = {21: "1-mo", 63: "3-mo", 126: "6-mo"}.get(best_lb or 0, f"{best_lb}d")
    a.add(Criterion(
        "leadership_pctile", best_pctile >= need, f"Leadership ({months})",
        value=best_ret, threshold=None, unit="pct", hard=True,
        detail=(f"top {100 - best_pctile:.1f}% of universe (gate: top {lead_cfg['top_pct']}%)"
                if best_pctile >= 0 else "no ranking available"),
    ))

    # ---- 2. Consolidation shape (HARD: one must exist) ------------------------
    limit = cons_cfg["max_range_pct"]
    cons = find_consolidation(df, *cons_cfg["primary_days"], max_range_pct=limit)
    bucket = "primary"
    if cons is None or cons["range_pct"] > limit:
        wide = find_consolidation(df, *cons_cfg["secondary_days"], max_range_pct=limit)
        if wide is not None and wide["range_pct"] <= limit:
            cons, bucket = wide, "secondary"

    if cons is None:
        a.add(Criterion("consolidation_days", False, "Consolidation", hard=True,
                        detail="none found"))
        return _finish(ticker, df, a, cfg, asof, None, None)

    a.add(Criterion(
        "consolidation_range_pct", cons["range_pct"] <= cons_cfg["max_range_pct"],
        f"Consolidation ({cons['days']}d, {bucket})",
        value=cons["range_pct"], threshold=cons_cfg["max_range_pct"], unit="pct_abs",
        hard=True, detail=f"base {cons['base_low']:.2f}-{cons['base_high']:.2f}",
    ))
    a.add(Criterion("consolidation_days", True, "Consolidation length",
                    value=cons["days"], unit="int", weight=0.0))

    # ---- 3. Prior impulse (HARD) ---------------------------------------------
    imp = impulse_gain(df, exclude_last=int(cons["days"]), lookback=b["impulse"]["lookback_max"])
    a.add(Criterion(
        "impulse_gain", imp is not None and imp >= b["impulse"]["min_gain"],
        "Prior impulse", value=imp, threshold=b["impulse"]["min_gain"], unit="pct",
        hard=True, detail=f"in the {b['impulse']['lookback_max']}d before the base",
    ))

    # ---- 4. Soft quality criteria (score, never reject) ----------------------
    atr_r = atr_contraction(df)
    a.add(Criterion("atr_contraction", atr_r is not None and atr_r <= cons_cfg["atr_contraction_max"],
                    "Range tightening (ATR5/ATR20)", value=atr_r,
                    threshold=cons_cfg["atr_contraction_max"], unit="ratio", weight=1.5))

    vol_r = volume_contraction(df, int(cons["days"]))
    a.add(Criterion("volume_contraction", vol_r is not None and vol_r <= cons_cfg["volume_contraction_max"],
                    "Volume drying up", value=vol_r,
                    threshold=cons_cfg["volume_contraction_max"], unit="ratio", weight=1.5,
                    detail="consolidation vs prior impulse"))

    hl = ascending_lows_count(df.tail(int(cons["days"]) + 5))
    a.add(Criterion("ascending_lows", hl >= 2, "Higher lows", value=hl, threshold=2,
                    unit="int", weight=1.0, detail="ascending swing lows"))

    d10 = dist_from_ma(df, 10)
    a.add(Criterion("dist_from_ma10", d10 is not None and abs(d10) <= cons_cfg["ma_proximity_pct"],
                    "Riding the 10-day", value=d10,
                    threshold=cons_cfg["ma_proximity_pct"], unit="pct", weight=1.0))

    stacked = ma_stack_rising(df, (10, 20, 50), cfg["regime"]["slope_lookback"])
    a.add(Criterion("ma_stack_rising", stacked, "MA stack", value=stacked, weight=1.5,
                    detail="10>20>50 and all rising"))

    return _finish(ticker, df, a, cfg, asof, cons, bucket)


def _finish(ticker, df, a: Assessment, cfg, asof, cons, bucket) -> Candidate | None:
    if not a.eligible:
        return None

    price = float(df["Close"].iloc[-1])
    adr = adr_pct(df, cfg["breakout"]["adr_period"])
    size = estimate(price, adr, cfg)

    levels = {"last_close": round(price, 2)}
    if cons:
        levels |= {
            "base_high": round(cons["base_high"], 2),
            "base_low": round(cons["base_low"], 2),
            "basis": f"{cons['days']}-day consolidation ({bucket})",
        }
    for n in (10, 20, 50):
        m = sma(df["Close"], n)
        if not m.isna().all():
            levels[f"ma{n}"] = round(float(m.iloc[-1]), 2)
    levels |= {
        "prior_day_high": round(float(df["High"].iloc[-1]), 2),
        "prior_day_low": round(float(df["Low"].iloc[-1]), 2),
    }
    levels |= size.as_dict()
    levels["adr_note"] = (
        f"eligible only while stop distance stays ≤ {adr * 100:.1f}% (§2.3) — "
        "if the low of day is wider, SKIP the trade; never widen the stop"
        if adr else "ADR unavailable — cannot apply the §2.3 gate"
    )

    a.flag("Exit is one rule for every long (§2.4): partial 1/3-1/2 into strength days 3-5, "
           "stop to breakeven, then exit on a CLOSE below the 10- or 20-day MA")

    return Candidate(
        ticker=ticker, setup="breakout", asof=asof, score=a.score,
        why=a.why, flags=a.flags, metrics=a.metrics, key_levels=levels,
    )


def run(bars: dict[str, pd.DataFrame], cfg: dict, asof: str) -> list[Candidate]:
    ranks = leadership_ranks(bars, cfg["breakout"]["leadership"]["lookbacks"])
    out = []
    for t, df in bars.items():
        try:
            c = screen_one(t, df, ranks.get(t, {}), cfg, asof)
        except Exception:
            continue
        if c:
            out.append(c)
    return sorted(out, key=lambda c: c.score, reverse=True)
