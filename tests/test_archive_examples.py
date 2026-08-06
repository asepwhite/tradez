"""Regression suite built from the annotated charts in LEARNINGS.md.

These are the strongest tests available: a screen that cannot find $ENPH on 2022-07-26 or
$LAZR in Dec 2020 is wrong regardless of how reasonable its code reads.

Network-dependent, so marked `archive` and skipped by default:
    uv run pytest -m archive -v
"""

from __future__ import annotations

from datetime import date, timedelta

import pandas as pd
import pytest

from tradez.config import load_config
from tradez.data.yfinance_provider import YFinanceProvider
from tradez.indicators import consecutive_up_days, find_consolidation, impulse_gain, run_gain
from tradez.screens import breakout, ep, parabolic

pytestmark = pytest.mark.archive

CFG = load_config()


@pytest.fixture(scope="module")
def provider():
    return YFinanceProvider()


def bars_upto(provider, ticker: str, asof: date, days: int = 400) -> pd.DataFrame:
    """Bars strictly up to and including `asof` — no lookahead."""
    got = provider.daily_bars([ticker], asof - timedelta(days=days), asof)
    df = got.get(ticker)
    assert df is not None and not df.empty, f"no bars for {ticker} @ {asof}"
    idx = df.index.tz_localize(None) if df.index.tz is not None else df.index
    return df[idx <= pd.Timestamp(asof)]


# --------------------------------------------------------------- breakouts
# §2 examples. Prices are split-adjusted, so the blog's raw levels are scaled
# (TSLA did 5:1 in Aug 2020 — the blog's $145-170 base reads ~$29-34 here).

BREAKOUTS = [
    # 2020-06-29 is the tight base (8.0% range over 5 days). By 07-06 TSLA is already
    # mid-breakout and the "consolidation" range is 45% — you screen the base, not the move.
    ("TSLA", date(2020, 6, 29), "blog: May-Jun base, July breakout"),
    ("MNKD", date(2013, 5, 10), "blog: $8->$22 then a tight pause"),
    ("AXON", date(2004, 1, 12), "blog: $AAXN descending triangle ~$6.50-7.50"),
]


@pytest.mark.parametrize("ticker,asof,note", BREAKOUTS)
def test_breakout_structure_present(provider, ticker, asof, note):
    """The structural criteria must fire: a consolidation exists and a prior impulse preceded it."""
    df = bars_upto(provider, ticker, asof)
    cons = find_consolidation(df, *CFG["breakout"]["consolidation"]["primary_days"])
    assert cons is not None, f"{ticker} {asof}: no consolidation found ({note})"

    imp = impulse_gain(df, exclude_last=int(cons["days"]),
                       lookback=CFG["breakout"]["impulse"]["lookback_max"])
    assert imp is not None, f"{ticker}: impulse not computable"
    assert imp >= CFG["breakout"]["impulse"]["min_gain"], (
        f"{ticker} {asof}: prior impulse {imp:.1%} below the "
        f"{CFG['breakout']['impulse']['min_gain']:.0%} gate ({note})"
    )


@pytest.mark.parametrize("ticker,asof,note", BREAKOUTS)
def test_breakout_emits_candidate(provider, ticker, asof, note):
    """With leadership granted, the screen must emit a candidate with populated `why`."""
    df = bars_upto(provider, ticker, asof)
    top = {lb: {"ret": 1.0, "pctile": 99.9} for lb in CFG["breakout"]["leadership"]["lookbacks"]}
    c = breakout.screen_one(ticker, df, top, CFG, asof.isoformat())
    assert c is not None, f"{ticker} {asof}: no candidate emitted ({note})"
    assert c.why, "why must never be empty"
    assert any("Consolidation" in w for w in c.why)
    assert c.key_levels.get("base_high") and c.key_levels.get("base_low")


# ---------------------------------------------------------- parabolic short
# §4 examples. The day count is the critical guard.

PARABOLIC = [
    # $LAZR (blog, Dec 2020) is NOT reachable on free data: it traded as Gores
    # Metropoulos until the Dec-2020 SPAC merger and Yahoo dropped the pre-merger
    # history entirely. That is a concrete instance of the §8.5 limitation, and the
    # reason the book's LAES example is used instead.
    ("LAES", date(2024, 12, 27), "book: $2->$11 in five straight up days, Dec 2024"),
    ("AIG", date(2009, 3, 20), "blog: vertical squeeze to ~$36 in days"),
]


@pytest.mark.parametrize("ticker,asof,note", PARABOLIC)
def test_parabolic_had_the_run(provider, ticker, asof, note):
    df = bars_upto(provider, ticker, asof)
    gain = run_gain(df, 10)
    assert gain is not None and gain > 0.40, (
        f"{ticker} {asof}: 10-day run gain {gain} too small for a parabolic ({note})"
    )


def test_laes_day_count_matches_the_book(provider):
    """§4.1's hardest rule, against the exact trade described in the book.

    "Initially, I was early on the trade, selling on the third straight up day and then
    being stopped out at a loss. But then I nailed the short trade on day five."

    So the day count must be BELOW the gate on 12-23 and at/above it later. This is the
    single most important guard in the parabolic screen: "I never go short on day one, no
    matter how much the stock is up. I've seen stocks go up 1,000% in one day."
    """
    gate = CFG["parabolic"]["short"]["min_consecutive_up_days"]

    early = bars_upto(provider, "LAES", date(2024, 12, 23))
    assert consecutive_up_days(early) < gate, "12-23 should be too early to short"
    assert parabolic.screen_short("LAES", early, 5e8, CFG, "2024-12-23") is None, (
        "day-count guard failed — emitted a candidate before day 3"
    )

    late = bars_upto(provider, "LAES", date(2024, 12, 27))
    assert consecutive_up_days(late) >= gate, "12-27 was day five per the book"


def test_parabolic_short_carries_risk_warnings(provider):
    """§4.7 warnings are mandatory: none of them is visible in free data."""
    df = bars_upto(provider, "LAES", date(2024, 12, 27))
    c = parabolic.screen_short("LAES", df, 5e8, CFG, "2024-12-27")
    assert c is not None, "LAES on day five should qualify"
    joined = " ".join(c.flags).lower()
    for token in ("borrow", "halt", "half"):
        assert token in joined, f"missing §4.7 warning about {token}"
    assert any("Consecutive up days" in w for w in c.why), "day count must be visible in `why`"


# ------------------------------------------------------------------- EP
# §3 examples. ENPH 2022-07-26 is Bonde's own case study.

EPS = [
    # Earnings hit AFTER the close on 07-26, so the EP DAY is 07-27: gap +8.9%,
    # close +17.9%, volume 11.8M vs ~2.9M ADV. Bonde's "up around 17%" matches.
    ("ENPH", date(2022, 7, 27), "Bonde case study: EPS $1.07 vs $0.84, +17.9% day"),
    ("SMCI", date(2024, 1, 19), "book: 'picture-perfect five-star setup' he missed"),
    ("PTON", date(2024, 8, 22), "book: neglected pandemic highflyer"),
]


def test_enph_case_study_is_not_filtered_out(provider):
    """The calibration guard: Bonde's own case study must survive the gates.

    ENPH gapped +8.9% on ~4x ADV — below §3.1's STATED 10% and ~10x — and then ran
    $216 -> $340. Gating at the stated numbers rejects the canonical example, so the
    gates are floors and the stated ideals are scored. If this test fails, the gates have
    been tightened back past the evidence.
    """
    df = bars_upto(provider, "ENPH", date(2022, 7, 27))
    prev = float(df["Close"].iloc[-2])
    gap = float(df["Open"].iloc[-1]) / prev - 1.0
    adv = float(df["Volume"].iloc[-51:-1].mean())
    vmult = float(df["Volume"].iloc[-1]) / adv

    assert gap >= CFG["ep"]["min_gap_pct"], f"gap {gap:.2%} below the floor"
    assert vmult >= CFG["ep"]["min_volume_mult"], f"volume {vmult:.1f}x below the floor"
    # And it should NOT reach the stated ideals — that is the whole point.
    assert gap < CFG["ep"]["ideal_gap_pct"]
    assert vmult < CFG["ep"]["ideal_volume_mult"]


@pytest.mark.parametrize("ticker,asof,note", EPS)
def test_ep_gap_and_volume_present(provider, ticker, asof, note):
    """The two hard mechanical gates must be satisfiable on the real EP day."""
    df = bars_upto(provider, ticker, asof)
    assert len(df) > 60, f"{ticker}: insufficient history"

    prev = float(df["Close"].iloc[-2])
    gap = float(df["Open"].iloc[-1]) / prev - 1.0
    adv = float(df["Volume"].iloc[-51:-1].mean())
    vmult = float(df["Volume"].iloc[-1]) / adv

    assert gap >= CFG["ep"]["min_gap_pct"] or vmult >= CFG["ep"]["min_volume_mult"], (
        f"{ticker} {asof}: gap {gap:.1%} and volume {vmult:.1f}x both below gates ({note})"
    )
    assert vmult > 2.0, f"{ticker} {asof}: volume only {vmult:.1f}x ADV ({note})"


def test_ep_volume_scaling_is_time_dependent():
    """A 07:30 run must not demand full-session volume (§3.1)."""
    from datetime import datetime

    base = CFG["ep"]["min_volume_mult"]
    at_730, note730 = ep.scale_volume_threshold(base, datetime(2026, 7, 27, 7, 30))
    at_open, _ = ep.scale_volume_threshold(base, datetime(2026, 7, 27, 9, 30))
    eod, _ = ep.scale_volume_threshold(base, None)

    assert at_730 < at_open, "threshold must be lower pre-market than at the open"
    assert at_open == base == eod
    assert "07:30" in note730


def test_ep_neglect_filter_rejects_an_already_run_stock(provider):
    """§3.1: a stock that already ran into the print is not a surprise.

    NVDA in early 2024 had huge earnings gaps but had already tripled — the neglect gate
    must reject it, which is what separates an EP from 'any earnings gap'.
    """
    df = bars_upto(provider, "NVDA", date(2024, 2, 22))
    from tradez.indicators import ret_over

    r126 = ret_over(df, 126)
    assert r126 is not None and r126 > CFG["ep"]["neglect"]["max_return_126d"], (
        f"NVDA 6-mo return {r126:.1%} — expected to exceed the neglect gate"
    )
    c = ep.screen_one("NVDA", df, None, None, [], CFG, "2024-02-22")
    assert c is None, "NVDA Feb-2024 should be rejected by the neglect gate, not emitted"


# ------------------------------------------------------- TRAD-1: the missed EP
# The one case in this file that came from a live miss rather than the source material.
#
# PLTR reported AMC on 2026-08-03 and opened 2026-08-04 at 145.15 against a 125.65 close:
# +15.5% on 4.3x ADV, closing +29.45%. The pre-market run that morning returned nothing.
# Three separate causes, each of which this pins:
#   * the morning window screened only that day's BMO reporters, so an after-close name
#     was structurally invisible on the one morning its gap existed;
#   * `earnings_universe` ignored `asof` entirely, so no window was date-filtered at all;
#   * the bar cache claimed coverage it did not have and served 2026-07-31 bars.

PLTR_EP_DAY = date(2026, 8, 4)
PLTR_REPORTED = date(2026, 8, 3)


def test_pltr_the_missed_ep_scores_on_the_gap_day(provider):
    """The screen itself was never the problem — prove it, so a future refactor cannot
    quietly move the thresholds past this case."""
    df = bars_upto(provider, "PLTR", PLTR_EP_DAY)
    c = ep.screen_one("PLTR", df, None, None, [], CFG, PLTR_EP_DAY.isoformat())

    assert c is not None, "PLTR 2026-08-04 must pass the hard gates — it is the TRAD-1 case"
    assert c.metrics["gap_pct"] > 0.15, f"gap was {c.metrics['gap_pct']:.1%}"
    assert c.metrics["volume_mult"] > 3.0, f"volume was {c.metrics['volume_mult']:.1f}x"
    # Neglect is what makes it an EP rather than "any earnings gap": PLTR had gone
    # sideways-to-down for six months into the print.
    assert c.metrics["neglect_ret_126d"] <= CFG["ep"]["neglect"]["max_return_126d"]


def test_pltr_is_in_the_premarket_window_on_the_gap_morning(provider):
    """The actual bug. An AMC reporter's gap opens the NEXT morning, and that morning's
    window has to contain it."""
    events = provider.earnings_calendar(PLTR_REPORTED, PLTR_EP_DAY + timedelta(days=1))
    pltr = [e for e in events if e.ticker == "PLTR"]
    assert pltr, "PLTR missing from the earnings calendar entirely"
    assert ep.event_session(pltr[0]) == PLTR_REPORTED
    assert pltr[0].timing == "AMC"

    morning = ep.earnings_universe(
        events, PLTR_EP_DAY, window="premarket", prev_session=PLTR_REPORTED
    )
    assert "PLTR" in {e.ticker for e in morning}, (
        "PLTR must be screened on 2026-08-04 pre-market — this is TRAD-1"
    )

    # ...and it must NOT be in that evening's pending queue, which is for names that have
    # not reported yet.
    pending = ep.earnings_universe(events, PLTR_EP_DAY, window="pending")
    assert "PLTR" not in {e.ticker for e in pending}


def test_pltr_is_in_the_pending_queue_the_night_it_reports(provider):
    """The evening before: no gap exists, so it is a dossier target, not a candidate."""
    events = provider.earnings_calendar(PLTR_REPORTED, PLTR_REPORTED + timedelta(days=1))
    pending = ep.earnings_universe(events, PLTR_REPORTED, window="pending")
    assert "PLTR" in {e.ticker for e in pending}

    df = bars_upto(provider, "PLTR", PLTR_REPORTED)
    c = ep.screen_one("PLTR", df, None, None, [], CFG, PLTR_REPORTED.isoformat(),
                      require_gap=False, setup="ep_pending")
    assert c is not None, "a pending name must survive — the gap gate cannot apply yet"
    assert c.metrics["gap_pct"] is None
    assert any("gap_pct" in u for u in c.unscored), "the gap must be UNSCORED, not failed"
    assert "shares_at_adr_width" not in c.key_levels, (
        "no share estimate before the gap — it would be wrong by the size of the gap"
    )
