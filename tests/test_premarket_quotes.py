"""Turning pre-market prints into a gap — TRAD-1.

The 07:30 run has no daily bar for today, so the gap has to come from live pre-market
prints. Before this existed, `screen_one` fell through to `Open[-1]/Close[-2]` off DAILY
bars, which at 07:30 means the previous session — the pre-market report was showing
yesterday's gaps as this morning's opportunities, and the only run that ever produced EP
candidates (2026-07-31) surfaced three names that had all reported the day before.
"""

from __future__ import annotations

from datetime import date

import pandas as pd

from tradez.screens.ep import quotes_from_premarket


def frame(dates: list[str], close: float = 100.0, volume: float = 1_000_000) -> pd.DataFrame:
    idx = pd.DatetimeIndex([pd.Timestamp(d) for d in dates])
    return pd.DataFrame(
        {"Open": close, "High": close, "Low": close, "Close": close, "Volume": volume},
        index=idx,
    )


def long_frame(periods: int = 200, close: float = 100.0) -> pd.DataFrame:
    """A flat frame long enough for the 126-day neglect lookback to be computable.

    Flat means zero 6-month return, so the neglect gate passes and whatever the test is
    actually about is what decides the outcome.
    """
    idx = pd.date_range("2025-11-03", periods=periods, freq="B")
    return pd.DataFrame(
        {"Open": close, "High": close, "Low": close, "Close": close, "Volume": 1_000_000},
        index=idx,
    )


SETTLED = ["2026-08-03", "2026-08-04"]


class TestGapArithmetic:
    def test_gap_is_measured_against_the_last_settled_close(self):
        bars = {"A": frame(SETTLED, close=100.0)}
        pre = {"A": {"price": 115.0, "volume": 500_000, "session": date(2026, 8, 5)}}
        q = quotes_from_premarket(bars, pre)
        assert q["A"]["gap_pct"] == pytest_approx(0.15)
        assert q["A"]["basis"] == "premarket"

    def test_volume_multiple_is_raw_not_annualised(self):
        """The gate is scaled by elapsed pre-market time, never the observation — that is
        what lets the report say '3.1x ADV as of 07:30, still building' honestly."""
        bars = {"A": frame(SETTLED * 30, close=100.0, volume=1_000_000)}
        pre = {"A": {"price": 100.0, "volume": 250_000, "session": date(2026, 8, 5)}}
        q = quotes_from_premarket(bars, pre)
        assert q["A"]["volume_mult"] == pytest_approx(0.25)

    def test_short_history_leaves_volume_unscored_not_zero(self):
        bars = {"A": frame(SETTLED, close=100.0)}
        pre = {"A": {"price": 110.0, "volume": 500_000, "session": date(2026, 8, 5)}}
        assert quotes_from_premarket(bars, pre)["A"]["volume_mult"] is None


class TestStalePrintsAreRefused:
    def test_a_print_older_than_the_last_settled_bar_is_dropped(self):
        """Run before 04:00 ET and yfinance's newest minute bar is YESTERDAY's
        after-hours. Reading a pre-market session off it gives yesterday's gap against
        yesterday's close, presented as this morning's — the exact TRAD-1 failure."""
        bars = {"A": frame(SETTLED, close=100.0)}
        pre = {"A": {"price": 115.0, "volume": 500_000, "session": date(2026, 8, 4)}}
        assert quotes_from_premarket(bars, pre) == {}

    def test_a_print_from_the_same_day_as_the_last_bar_is_dropped(self):
        bars = {"A": frame(SETTLED, close=100.0)}
        pre = {"A": {"price": 115.0, "volume": 1, "session": date(2026, 8, 3)}}
        assert quotes_from_premarket(bars, pre) == {}

    def test_a_genuinely_new_print_survives(self):
        bars = {"A": frame(SETTLED, close=100.0)}
        pre = {"A": {"price": 115.0, "volume": 500_000, "session": date(2026, 8, 5)}}
        assert "A" in quotes_from_premarket(bars, pre)


class TestUnmeasurableVolumeIsUnscoredNotFailed:
    """Free data streams pre-market PRICES but leaves every minute bar's volume at 0
    until the session closes. A live 07:30 run therefore cannot measure volume at all.

    Gating on it would mean the live pre-market screen never emits a candidate under any
    circumstances, while looking exactly like an ordinary "no candidates today" — the
    TRAD-1 failure one layer down. Design rule 5: unscored, never a failed test.
    """

    def test_zero_reported_volume_is_treated_as_unavailable(self):
        bars = {"A": frame(SETTLED * 30, close=100.0)}
        pre = {"A": {"price": 115.0, "volume": 0, "session": date(2026, 8, 5)}}
        assert quotes_from_premarket(bars, pre)["A"]["volume_mult"] is None

    def test_a_gapper_with_no_volume_data_still_becomes_a_candidate(self):
        from tradez.config import load_config

        cfg = load_config()
        c = ep_screen(cfg, long_frame(), gap_pct=0.15, volume_mult=None,
                      basis="premarket")
        assert c is not None, "an unmeasurable volume must not reject a qualifying gap"
        assert any("volume_mult" in u for u in c.unscored)
        assert any("VOLUME UNCHECKED" in f for f in c.flags), (
            "the trader has to be told the screen could not check this"
        )

    def test_measurable_volume_below_the_floor_still_rejects(self):
        """The gate must keep working wherever the number actually exists — the EOD and
        replay paths read real volume off settled bars."""
        from tradez.config import load_config

        cfg = load_config()
        assert ep_screen(cfg, long_frame(), gap_pct=0.15, volume_mult=0.5) is None


def ep_screen(cfg, df, **kw):
    from tradez.screens.ep import screen_one

    return screen_one("A", df, None, None, [], cfg, "2026-08-05", now_et=None, **kw)


class TestNoSilentFallbackToYesterdaysBar:
    """The fallback that reads gap/volume off the last daily bar must be OFF for a live
    pre-market run, where that bar is the previous session.

    Without this, a name with no pre-market volume gets yesterday's volume ratio (~1.0x)
    computed for it and is then rejected against a 3.0x gate — a number that describes a
    different day entirely, gating a decision about this one.
    """

    def test_premarket_basis_does_not_borrow_yesterdays_volume(self):
        from tradez.config import load_config

        cfg = load_config()
        c = ep_screen(load_config(), long_frame(), gap_pct=0.15, volume_mult=None,
                      basis="premarket")
        assert c is not None
        assert c.metrics["volume_mult"] is None, (
            "volume was borrowed from the previous session instead of left unscored"
        )

    def test_settled_basis_still_uses_the_bar(self):
        """The EOD and replay paths depend on exactly this fallback — it must survive."""
        from tradez.config import load_config

        c = ep_screen(load_config(), long_frame(), gap_pct=0.15, volume_mult=None,
                      basis="settled_bar")
        # Flat synthetic volume gives 1.0x, below the 3.0x floor — so it is REJECTED,
        # which proves the number was computed rather than skipped.
        assert c is None


class TestMissingInputs:
    def test_ticker_without_bars_is_skipped(self):
        pre = {"GHOST": {"price": 10.0, "volume": 1, "session": date(2026, 8, 5)}}
        assert quotes_from_premarket({}, pre) == {}

    def test_ticker_without_a_price_is_skipped(self):
        bars = {"A": frame(SETTLED)}
        pre = {"A": {"price": None, "volume": 1, "session": date(2026, 8, 5)}}
        assert quotes_from_premarket(bars, pre) == {}

    def test_no_premarket_data_at_all_yields_no_quotes(self):
        assert quotes_from_premarket({"A": frame(SETTLED)}, {}) == {}


def pytest_approx(v):
    import pytest

    return pytest.approx(v, rel=1e-9)
