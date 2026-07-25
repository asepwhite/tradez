"""Episodic Pivot — LEARNINGS.md §3.

"Episodic pivot is a catalyst-based setup... it is not a chart pattern, it is not
something which you see on a breakout scan." So this screen deliberately does ~70% of
the job; the remaining ~30% is semantic (is the catalyst game-changing? how big is the
guidance surprise? how many analysts raised targets? is this an emerging theme?) and is
handled by the agent via /ep-dossier.

Two structural facts drive the design:

  * The universe is "stocks that reported earnings last night / this morning" (§3.3).
    That is 50-400 names in earnings season, NOT 6,000 — which is the difference between
    feasible and impossible against a rate-limited free API.
  * The BMO/AMC split from the earnings calendar maps onto the two-window schedule:
    after-close reporters are known the previous evening and get researched then;
    before-open reporters are the only ones needing morning work.

Calibration warning worth keeping in view: Bonde had TWO qualifying names in an entire
earnings season, while "people find 5 EPs in a day or 10 EPs in a day... their criteria
is really very broad — they are looking for any earnings gap as an EP." If this screen
starts producing several high scorers a day, the thresholds are wrong, not the market.
"""

from __future__ import annotations

from datetime import date, datetime, time

import pandas as pd

from ..candidates import Candidate
from ..criteria import Assessment, Criterion
from ..data.base import EarningsEvent, Fundamentals
from ..indicators import adr_pct, dollar_volume, ret_over, shakeout_pct, sma
from ..sizing import estimate

# Pre-market session opens at 04:00 ET; the regular open is 09:30.
_PREMARKET_OPEN = time(4, 0)
_REGULAR_OPEN = time(9, 30)


def scale_volume_threshold(base_mult: float, now_et: datetime | None) -> tuple[float, str]:
    """Scale the volume gate by how much of the pre-market session has elapsed.

    §3.1 wants ~10x average daily volume, but at 07:30 that volume has not arrived yet —
    it typically more than doubles by 09:30. Gating on the raw multiple mid-morning would
    reject genuine EPs for volume that simply has not happened. So the threshold scales
    with elapsed pre-market time and the report says "3.1x ADV as of 07:30, still
    building" rather than pass/fail.
    """
    if now_et is None:
        return base_mult, "full threshold (end-of-day data)"

    t = now_et.time()
    if t >= _REGULAR_OPEN:
        return base_mult, "full threshold (regular session)"
    if t <= _PREMARKET_OPEN:
        return base_mult * 0.10, "pre-market barely open"

    total = (
        datetime.combine(now_et.date(), _REGULAR_OPEN)
        - datetime.combine(now_et.date(), _PREMARKET_OPEN)
    ).total_seconds()
    done = (now_et - datetime.combine(now_et.date(), _PREMARKET_OPEN)).total_seconds()
    frac = max(0.05, min(1.0, done / total))
    return base_mult * frac, f"scaled to {frac:.0%} of pre-market elapsed at {t.strftime('%H:%M')} ET"


def prior_earnings_shakeout(
    df: pd.DataFrame, history: list[EarningsEvent], lookback: int
) -> tuple[float | None, int]:
    """Mean (open-low)/open on this ticker's last N earnings reactions — §3.4.

    Pure arithmetic, and it directly answers Bonde's question: does this specific name
    habitually shake out at the open? "I always go back and look at the last 2, 3, 4
    earnings and see how it did during those earnings."
    """
    if df is None or df.empty or not history:
        return None, 0
    vals = []
    for ev in history[:lookback]:
        try:
            d = pd.Timestamp(ev.when).tz_localize(None).normalize()
        except (TypeError, AttributeError):
            d = pd.Timestamp(ev.when).normalize()
        idx = df.index
        try:
            naive = idx.tz_localize(None) if idx.tz is not None else idx
        except (AttributeError, TypeError):
            naive = idx
        after = [i for i, ts in enumerate(naive) if ts >= d]
        if not after:
            continue
        row = df.iloc[after[0]]
        v = shakeout_pct(float(row["Open"]), float(row["Low"]))
        if v is not None:
            vals.append(v)
    return (sum(vals) / len(vals) if vals else None), len(vals)


def screen_one(
    ticker: str,
    df: pd.DataFrame,
    fund: Fundamentals | None,
    event: EarningsEvent | None,
    history: list[EarningsEvent],
    cfg: dict,
    asof: str,
    gap_pct: float | None = None,
    volume_mult: float | None = None,
    now_et: datetime | None = None,
) -> Candidate | None:
    e = cfg["ep"]
    a = Assessment()
    unscored: list[str] = []

    # ---- 1. The gap (HARD) ----------------------------------------------------
    if gap_pct is None and df is not None and len(df) >= 2:
        prev = float(df["Close"].iloc[-2])
        gap_pct = (float(df["Open"].iloc[-1]) / prev - 1.0) if prev > 0 else None
    a.add(Criterion(
        "gap_pct", gap_pct is not None and gap_pct >= e["min_gap_pct"], "Gap up",
        value=gap_pct, threshold=e["min_gap_pct"], unit="pct", hard=True,
    ))

    # ---- 2. Volume, time-scaled (HARD) ---------------------------------------
    need_mult, scale_note = scale_volume_threshold(e["min_volume_mult"], now_et)
    if volume_mult is None and df is not None and len(df) > 50:
        adv = float(df["Volume"].iloc[-51:-1].mean())
        volume_mult = float(df["Volume"].iloc[-1]) / adv if adv > 0 else None
    a.add(Criterion(
        "volume_mult", volume_mult is not None and volume_mult >= need_mult,
        "Volume vs ADV", value=volume_mult, threshold=need_mult, unit="ratio", hard=True,
        detail=scale_note + " — floor only; the ideal is scored separately",
    ))

    # §3.1's STATED ideals (10% gap, ~10x volume) are scored, not gated — see the
    # calibration note in screener.yml. A textbook EP scores on both; Bonde's own ENPH
    # example clears the floors but not the ideals, and was still a 60% move.
    a.add(Criterion(
        "gap_ideal", gap_pct is not None and gap_pct >= e["ideal_gap_pct"],
        "Gap at the §3.1 ideal", value=gap_pct, threshold=e["ideal_gap_pct"], unit="pct",
        weight=2.0, detail="the stated bar is 10%+",
    ))
    a.add(Criterion(
        "volume_ideal", volume_mult is not None and volume_mult >= e["ideal_volume_mult"],
        "Volume at the §3.1 ideal", value=volume_mult, threshold=e["ideal_volume_mult"],
        unit="ratio", weight=2.0,
        detail="the best trade their entire ADV in the first 15-30 minutes",
    ))

    # ---- 3. Neglect (HARD) — the one thing all three sources agree on ---------
    r126, r63 = ret_over(df, 126), ret_over(df, 63)
    neglected = (r126 is not None and r126 <= e["neglect"]["max_return_126d"]) and (
        r63 is None or r63 <= e["neglect"]["max_return_63d"]
    )
    a.add(Criterion(
        "neglect_ret_126d", neglected, "Neglect (6-mo return)", value=r126,
        threshold=e["neglect"]["max_return_126d"], unit="pct", hard=True,
        detail="§3.1 'if the stock has already made a big multi-month move into the gap-up, "
               "is it really a surprise to the market?'",
    ))
    a.add(Criterion("neglect_ret_63d", r63 is not None and r63 <= e["neglect"]["max_return_63d"],
                    "Neglect (3-mo return)", value=r63,
                    threshold=e["neglect"]["max_return_63d"], unit="pct", weight=1.0))

    # ---- 4. Bonde's explosiveness checklist (§3.2) — ALL SOFT ----------------
    x = e["explosiveness"]
    cap = (fund.market_cap if fund else None) or (event.market_cap if event else None)

    bucket = "unknown"
    if cap:
        cb = e["cap_buckets"]
        if cap <= cb["explosive_max"]:
            bucket = "explosive (<$2B)"
        elif cap <= cb["good_max"]:
            bucket = "good (<$10B)"
        elif cap >= cb["delayed_entry_min"]:
            bucket = "TOO BIG — delayed-reaction entry only (§3.4)"
        else:
            bucket = "mid ($10-20B)"
    a.add(Criterion("market_cap", cap is not None and cap <= e["cap_buckets"]["good_max"],
                    "Market cap", value=cap, unit="musd", weight=2.0, detail=bucket))

    fl = fund.float_shares if fund else None
    if fl is None:
        unscored.append("float_shares")
    a.add(Criterion("float_shares", fl is not None and fl <= x["max_float_shares"],
                    "Float", value=fl, threshold=x["max_float_shares"], unit="int",
                    weight=2.0, detail="§3.2 lower float = more explosive"))

    dtc = fund.days_to_cover if fund else None
    if dtc is None:
        unscored.append("days_to_cover")
    a.add(Criterion("days_to_cover", dtc is not None and dtc >= x["min_days_to_cover"],
                    "Short interest", value=dtc, threshold=x["min_days_to_cover"],
                    unit="days", weight=2.0,
                    detail="§3.2 calls this the strongest explosiveness factor — shorts forced "
                           "to cover. NOTE: FINRA publishes twice monthly, so up to 2 weeks stale"))

    inst = fund.held_pct_institutions if fund else None
    if inst is None:
        unscored.append("held_pct_institutions")
    a.add(Criterion("held_pct_institutions",
                    inst is not None and inst <= x["max_held_pct_institutions"],
                    "Institutional ownership", value=inst,
                    threshold=x["max_held_pct_institutions"], unit="pct_abs", weight=1.5,
                    detail="§3.2 counter-intuitive: you want it LOW so funds must chase"))

    # fund_count is genuinely unobtainable free. §3.2 rates it highly, so say so.
    unscored.append("fund_count (not available on free data — §3.2 rates this highly)")
    unscored.append("analyst_pt_raises (agent fetches from news — §3.2 needs 3+)")

    # ---- 5. Prior volume/news neglect (soft) ---------------------------------
    dv = dollar_volume(df, 50)
    a.add(Criterion("prior_dollar_volume", dv is not None and dv < 50_000_000,
                    "Quiet before the catalyst", value=dv, unit="musd", weight=1.0,
                    detail="§3.2 low prior volume = nobody was watching"))

    # ---- 6. Does this name shake out at the open? (§3.4, informational) ------
    sh, n_obs = prior_earnings_shakeout(df, history, e["shakeout_lookback_earnings"])
    if sh is not None:
        a.add(Criterion("prior_earnings_shakeout", True, "Prior earnings shakeout",
                        value=sh, unit="pct_abs", weight=0.0,
                        detail=f"mean (open-low)/open over last {n_obs} earnings — "
                               "§3.4 predicts whether to expect an opening shakeout"))

    # ---- 7. Surprise size (soft) --------------------------------------------
    surp = event.surprise_pct if event else None
    if surp is not None:
        a.add(Criterion("eps_surprise_pct", surp >= 10.0, "EPS surprise", value=surp,
                        threshold=10.0, unit="", weight=1.5,
                        detail="§3.2: guidance far above consensus is the engine. "
                               "The agent must check GUIDANCE, not just the print"))
    else:
        unscored.append("eps_surprise_pct")

    if fund and fund.sector in cfg["universe"]["exclude_sectors"]:
        return None

    if not a.eligible:
        return None

    price = float(df["Close"].iloc[-1])
    adr = adr_pct(df)
    levels = {"last_close": round(price, 2)}
    for n in (10, 20, 50):
        m = sma(df["Close"], n)
        if not m.isna().all():
            levels[f"ma{n}"] = round(float(m.iloc[-1]), 2)
    levels |= estimate(price, adr, cfg).as_dict()
    if event:
        levels["earnings_timing"] = event.timing or "unknown"
        levels["earnings_when"] = str(event.when)

    a.flag("Entry is YOUR call. §3.4 offers: ORH of the first 5-min bar, delayed entry after "
           "the opening shakeout resolves (~1 min), or a delayed-reaction entry on a later day")
    if cap and cap >= e["cap_buckets"]["delayed_entry_min"]:
        a.flag("§3.4 cap above $20B — these pull back after the event and give a better "
               "delayed-reaction entry. 'I don't need to enter Apple at the open'")
    a.flag("§3.6 ideal hold is WEEKS TO MONTHS, not a day trade. Decide before entry whether "
           "you will hold across the next earnings print")

    return Candidate(ticker=ticker, setup="ep", asof=asof, score=a.score, why=a.why,
                     flags=a.flags, metrics=a.metrics, key_levels=levels,
                     unscored=sorted(set(unscored)))


def run(
    bars: dict[str, pd.DataFrame],
    funds: dict[str, Fundamentals],
    events: dict[str, EarningsEvent],
    histories: dict[str, list[EarningsEvent]],
    cfg: dict,
    asof: str,
    now_et: datetime | None = None,
    quotes: dict[str, dict] | None = None,
) -> list[Candidate]:
    out = []
    quotes = quotes or {}
    for t, df in bars.items():
        q = quotes.get(t, {})
        try:
            c = screen_one(
                t, df, funds.get(t), events.get(t), histories.get(t, []), cfg, asof,
                gap_pct=q.get("gap_pct"), volume_mult=q.get("volume_mult"), now_et=now_et,
            )
        except Exception:
            continue
        if c:
            out.append(c)
    return sorted(out, key=lambda c: c.score, reverse=True)


def earnings_universe(
    events: list[EarningsEvent], asof: date, window: str = "both"
) -> list[EarningsEvent]:
    """Split the calendar by BMO/AMC — the basis of the two-window schedule (§3.3).

    `window="amc"` selects names that reported after yesterday's close: known the
    previous evening, so they get researched during the EOD run.
    `window="bmo"` selects this morning's reporters — the only set needing morning work.
    """
    if window == "both":
        return events
    want = "AMC" if window == "amc" else "BMO"
    # Names with UNKNOWN timing are included in the EOD ("amc") window rather than
    # dropped. Yahoo only publishes BMO/AMC for upcoming earnings, so a replay run sees
    # unknown timing for everything; silently dropping those would empty the screen while
    # looking like a clean result. Recall-favouring: better seen at EOD than never.
    if window == "amc":
        return [e for e in events if (e.timing or "").upper() in (want, "")]
    return [e for e in events if (e.timing or "").upper() == want]
