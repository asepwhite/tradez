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
  * The window that matters is WHEN THE GAP IS OBSERVABLE, which is not the same as when
    the catalyst is known. An after-close release is known the previous evening — but it
    has not gapped yet, and the gap is the hard criterion. So the evening run surfaces
    tonight's reporters as a dossier queue with the gap unscored, and the morning run
    screens the previous session's after-close reporters alongside this morning's
    before-open ones. Conflating "known" with "measurable" is what missed PLTR (TRAD-1).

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
_ET = "America/New_York"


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
    require_gap: bool = True,
    setup: str = "ep",
    basis: str | None = None,
) -> Candidate | None:
    """Score one name against §3.

    `require_gap=False` is the EOD "pending catalyst" mode. A company reporting after
    tonight's close CANNOT have gapped yet, so gating on the gap rejects every one of them
    — which is why the EOD run had never emitted a single EP candidate in its life
    (TRAD-1). In that mode the gap and volume criteria become unscored rather than failed,
    exactly as design rule 5 requires of any field that could not be evaluated, and the
    name is surfaced as a dossier target for the evening instead of a candidate.
    """
    e = cfg["ep"]
    a = Assessment()
    unscored: list[str] = []

    # Reading gap or volume off the last daily bar is only meaningful when that bar IS the
    # session being screened — an EOD run, or a replay of a settled day. On a LIVE
    # pre-market run the last bar is the PREVIOUS session, so the fallback silently
    # computes yesterday's gap and yesterday's volume ratio and then gates on them. That
    # is the whole of TRAD-1, and it survives in the volume half unless the fallback is
    # switched off explicitly: a caller that supplied pre-market quotes has already told
    # us the session has not settled.
    bar_fallback_ok = basis != "premarket"

    # ---- 1. The gap (HARD, unless the catalyst has not landed yet) ------------
    if gap_pct is None and require_gap and bar_fallback_ok and df is not None and len(df) >= 2:
        prev = float(df["Close"].iloc[-2])
        gap_pct = (float(df["Open"].iloc[-1]) / prev - 1.0) if prev > 0 else None
    a.add(Criterion(
        "gap_pct", gap_pct is not None and gap_pct >= e["min_gap_pct"], "Gap up",
        value=gap_pct, threshold=e["min_gap_pct"], unit="pct", hard=require_gap,
        weight=0.0 if not require_gap else 1.0, not_applicable=not require_gap,
        detail="" if require_gap else "reports after tonight's close",
    ))

    # ---- 2. Volume, time-scaled (HARD, same exception) ------------------------
    need_mult, scale_note = scale_volume_threshold(e["min_volume_mult"], now_et)
    if (volume_mult is None and require_gap and bar_fallback_ok
            and df is not None and len(df) > 50):
        adv = float(df["Volume"].iloc[-51:-1].mean())
        volume_mult = float(df["Volume"].iloc[-1]) / adv if adv > 0 else None
    #
    # Volume that could not be MEASURED cannot be a hard gate. Free pre-market data
    # carries prices but no volume (see the limitations table), so during a live 07:30 run
    # `volume_mult` is None for everything. Failing the gate on that would mean the live
    # pre-market screen never emits a candidate under any circumstances, while looking
    # exactly like a clean "no candidates today" — the same silent-empty failure as
    # TRAD-1, one layer down. Design rule 5: unscored, never a failed test.
    vol_unknown = volume_mult is None
    a.add(Criterion(
        "volume_mult", volume_mult is not None and volume_mult >= need_mult,
        "Volume vs ADV", value=volume_mult, threshold=need_mult, unit="ratio",
        hard=require_gap and not vol_unknown,
        weight=0.0 if (not require_gap or vol_unknown) else 1.0,
        not_applicable=not require_gap or vol_unknown,
        detail=(scale_note + " — floor only; the ideal is scored separately")
        if require_gap and not vol_unknown else
        ("reports after tonight's close" if not require_gap
         else "no pre-market volume on free data — verify at the open"),
    ))
    if not require_gap:
        unscored.append("gap_pct (reports after tonight's close — no gap exists yet)")
        unscored.append("volume_mult (reports after tonight's close)")
    elif vol_unknown:
        unscored.append(
            "volume_mult (free data publishes no pre-market volume — §3.1's ~10x ADV is "
            "the single strongest confirmation and MUST be checked manually at the open)"
        )

    # §3.1's STATED ideals (10% gap, ~10x volume) are scored, not gated — see the
    # calibration note in screener.yml. A textbook EP scores on both; Bonde's own ENPH
    # example clears the floors but not the ideals, and was still a 60% move.
    #
    # In pending mode both ideals carry weight 0. Scoring a name down for failing to
    # exceed a gap it has not had yet would make the pending list rank by nothing but the
    # absence of data, and would put its scores on a different scale from real candidates.
    ideal_w = 2.0 if require_gap else 0.0
    vol_ideal_w = 0.0 if vol_unknown else ideal_w
    a.add(Criterion(
        "gap_ideal", gap_pct is not None and gap_pct >= e["ideal_gap_pct"],
        "Gap at the §3.1 ideal", value=gap_pct, threshold=e["ideal_gap_pct"], unit="pct",
        weight=ideal_w, not_applicable=not require_gap,
        detail="the stated bar is 10%+",
    ))
    a.add(Criterion(
        "volume_ideal", volume_mult is not None and volume_mult >= e["ideal_volume_mult"],
        "Volume at the §3.1 ideal", value=volume_mult, threshold=e["ideal_volume_mult"],
        unit="ratio", weight=vol_ideal_w, not_applicable=not require_gap or vol_unknown,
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
    if require_gap:
        levels |= estimate(price, adr, cfg).as_dict()
    if basis:
        levels["basis"] = basis
    if event:
        levels["earnings_timing"] = event.timing or "unknown"
        levels["earnings_when"] = str(event.when)

    if require_gap:
        a.flag("Entry is YOUR call. §3.4 offers: ORH of the first 5-min bar, delayed entry "
               "after the opening shakeout resolves (~1 min), or a delayed-reaction entry "
               "on a later day")
    else:
        # No share estimate above, deliberately: sizing off the pre-catalyst close is a
        # number that will be wrong by the size of the gap, and printing it would invite
        # exactly the pre-positioning §3 never asks for.
        a.flag("⏳ HAS NOT REPORTED YET — reports after tonight's close. There is no gap, no "
               "reaction volume and no share estimate here. This is a dossier target for "
               "tonight (§3.3), not a candidate. Re-screened tomorrow pre-market once the "
               "gap exists.")
    if require_gap and vol_unknown:
        a.flag("⚠ VOLUME UNCHECKED — free data publishes no pre-market volume, so this "
               "name cleared the gap floor ALONE. §3.1 wants ~10x ADV and §3.2 calls the "
               "first 15-30 minutes' volume the tell; a big gap on thin volume is the "
               "classic fade. Confirm volume on your broker before the open — this "
               "screen could not.")
    if basis == "settled_bar":
        a.flag("⚠ Gap and volume read from the SETTLED daily bar, not live pre-market data. "
               "This is the replay path — a live 07:30 run would have seen less volume. Do "
               "not read these numbers as what was knowable before the open.")
    if cap and cap >= e["cap_buckets"]["delayed_entry_min"]:
        a.flag("§3.4 cap above $20B — these pull back after the event and give a better "
               "delayed-reaction entry. 'I don't need to enter Apple at the open'")
    a.flag("§3.6 ideal hold is WEEKS TO MONTHS, not a day trade. Decide before entry whether "
           "you will hold across the next earnings print")

    return Candidate(ticker=ticker, setup=setup, asof=asof, score=a.score, why=a.why,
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
    require_gap: bool = True,
    setup: str = "ep",
    on_error=None,
) -> list[Candidate]:
    out = []
    quotes = quotes or {}
    for t, df in bars.items():
        q = quotes.get(t, {})
        try:
            c = screen_one(
                t, df, funds.get(t), events.get(t), histories.get(t, []), cfg, asof,
                gap_pct=q.get("gap_pct"), volume_mult=q.get("volume_mult"), now_et=now_et,
                require_gap=require_gap, setup=setup, basis=q.get("basis"),
            )
        except Exception as exc:
            # Never silent. A blanket `except: continue` here is how a systematic screen
            # failure looks identical to "no candidates today" — and "no candidates today"
            # is the EXPECTED output of this screen most days, so nobody would ever
            # question it. Report the name and the error class; keep going.
            if on_error is not None:
                on_error(t, exc)
            continue
        if c:
            out.append(c)
    return sorted(out, key=lambda c: c.score, reverse=True)


def event_session(event: EarningsEvent) -> date | None:
    """The ET calendar date an event was released on.

    Must be ET, not UTC. A release stamped 00:00 UTC is 19:00-20:00 ET the PREVIOUS day —
    the exact case `test_late_evening_release_is_still_amc` pins for timing. Taking the
    UTC date there would file an after-close report under the following session and the
    window filter would look right while selecting the wrong day.
    """
    when = event.when
    if when is None:
        return None
    try:
        ts = pd.Timestamp(when)
        ts = ts.tz_localize("UTC") if ts.tzinfo is None else ts
        return ts.tz_convert(_ET).date()
    except (TypeError, ValueError, AttributeError):
        return None


def earnings_universe(
    events: list[EarningsEvent],
    asof: date,
    window: str = "both",
    prev_session: date | None = None,
) -> list[EarningsEvent]:
    """Select the reporters whose gap is observable at a given point in the schedule.

    The BMO/AMC column alone is not the split (§3.3) — the split is *when the gap can be
    measured*, and for an after-close reporter that is the NEXT morning. Filtering on
    timing without also filtering on the session is what let PLTR through: it reported AMC
    on 2026-08-03, gapped +15.5% on 2026-08-04, and the 2026-08-04 pre-market run was
    looking only at that morning's BMO names (TRAD-1).

    `window="premarket"` — everything whose gap opens THIS morning: the previous session's
      after-close reporters, plus today's before-open reporters. This is the only moment
      an EP is both real and still tradeable.
    `window="pending"` — tonight's after-close reporters, seen by the EOD run. Their gap
      does not exist yet; they are dossier targets for the evening, screened with the gap
      criteria unscored rather than failed.

    Unknown-timing names ride with the after-close set in both windows. Yahoo only
    publishes BMO/AMC for UPCOMING earnings, so a replay sees unknown timing for
    everything; dropping them would empty the screen while looking like a clean result.
    Recall-favouring — better read and discarded than never surfaced.
    """
    if window == "both":
        return events

    def timing_of(e: EarningsEvent) -> str:
        return (e.timing or "").upper()

    if window == "pending":
        return [
            e for e in events
            if event_session(e) == asof and timing_of(e) in ("AMC", "")
        ]

    if window == "premarket":
        out = []
        for e in events:
            sess, tim = event_session(e), timing_of(e)
            if prev_session is not None and sess == prev_session and tim in ("AMC", ""):
                out.append(e)
            elif sess == asof and tim == "BMO":
                out.append(e)
        return out

    raise ValueError(f"unknown earnings window: {window!r}")


def _frame_last_date(df: pd.DataFrame) -> date | None:
    if df is None or df.empty:
        return None
    try:
        return pd.Timestamp(df.index[-1]).tz_localize(None).date()
    except (TypeError, AttributeError):
        return pd.Timestamp(df.index[-1]).date()


def quotes_from_premarket(
    bars: dict[str, pd.DataFrame],
    premarket: dict[str, dict],
    adv_lookback: int = 50,
) -> dict[str, dict]:
    """Turn raw pre-market observations into the gap and volume multiple the screen wants.

    Pure arithmetic over `(bars, premarket)`, per design rule 3 — the provider reports the
    last pre-market print and the cumulative pre-market volume, and the previous close and
    ADV come from the bars we already hold.

    Note the volume multiple is deliberately raw: pre-market volume measured against a
    full-day ADV is a small number at 07:30 by construction. `scale_volume_threshold`
    handles that by scaling the GATE, not by inflating the observation, so the report can
    honestly say "3.1x ADV as of 07:30, still building".
    """
    out: dict[str, dict] = {}
    for t, q in premarket.items():
        df = bars.get(t)
        if df is None or df.empty:
            continue

        # The print must be NEWER than every settled bar we hold. Run this before 04:00 ET
        # and the most recent minute bar yfinance has is yesterday's after-hours, so the
        # "pre-market session" extracted from it is yesterday's — which would produce a
        # gap of yesterday's pre-market against yesterday's close and report it as this
        # morning's. Using stale data as though it were current is the whole of TRAD-1;
        # refusing is the only safe answer.
        last_bar = _frame_last_date(df)
        sess = q.get("session")
        if sess is not None and last_bar is not None and sess <= last_bar:
            continue

        prev_close = float(df["Close"].iloc[-1])
        price, vol = q.get("price"), q.get("volume")
        if not prev_close or price is None:
            continue
        adv = (
            float(df["Volume"].iloc[-adv_lookback:].mean())
            if len(df) >= adv_lookback else None
        )
        # A pre-market volume of exactly zero is the feed declining to report, NOT a
        # genuine observation. Yahoo streams pre-market PRICES live but leaves every
        # minute bar's volume at 0 until the session closes, so a name gapping +8% on
        # heavy pre-market trade reads as 0.0x ADV. Passing that through as a real number
        # would fail the volume gate on every live candidate — the screen would look like
        # it ran and always find nothing. None means unscored, and unscored is honest.
        observed = vol if vol else None
        out[t] = {
            "gap_pct": price / prev_close - 1.0,
            "volume_mult": (observed / adv) if (adv and observed is not None) else None,
            "basis": "premarket",
        }
    return out
