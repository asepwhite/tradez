"""Indicator unit tests — synthetic data, no network."""

from __future__ import annotations

import pandas as pd
import pytest

from tradez.indicators import (
    adr_pct,
    ascending_lows_count,
    atr_contraction,
    consecutive_up_days,
    dist_from_ma,
    drop_from_peak,
    find_consolidation,
    ret_over,
    shakeout_pct,
)


def mk(closes, highs=None, lows=None, vols=None) -> pd.DataFrame:
    n = len(closes)
    idx = pd.date_range("2024-01-01", periods=n, freq="B")
    return pd.DataFrame(
        {
            "Open": closes,
            "High": highs or [c * 1.01 for c in closes],
            "Low": lows or [c * 0.99 for c in closes],
            "Close": closes,
            "Volume": vols or [1_000_000] * n,
        },
        index=idx,
    )


class TestConsecutiveUpDays:
    """This IS the §4.1 never-short-day-1 rule."""

    def test_counts_trailing_run(self):
        assert consecutive_up_days(mk([10, 9, 11, 12, 13])) == 3

    def test_zero_when_last_bar_is_down(self):
        assert consecutive_up_days(mk([10, 11, 12, 11])) == 0

    def test_day_one_of_a_rally_is_one_not_three(self):
        # A stock that collapsed then popped once: must read 1, so the screen
        # cannot fire. "I never go short on day one, no matter how much it is up."
        assert consecutive_up_days(mk([50, 40, 30, 60])) == 1

    def test_flat_close_breaks_the_run(self):
        assert consecutive_up_days(mk([10, 11, 11])) == 0


class TestAdr:
    def test_constant_range_recovers_exactly(self):
        # High = close*1.01, Low = close*0.99 -> H/L - 1 = 0.0202...
        df = mk([100.0] * 30)
        assert adr_pct(df, 20) == pytest.approx(0.0202, abs=1e-4)

    def test_none_when_too_short(self):
        assert adr_pct(mk([100.0] * 5), 20) is None


class TestReturns:
    def test_ret_over(self):
        assert ret_over(mk([100, 110, 121]), 2) == pytest.approx(0.21)

    def test_none_when_insufficient(self):
        assert ret_over(mk([100, 110]), 10) is None


class TestConsolidation:
    def test_stops_at_the_edge_of_the_base(self):
        """A ramp then 10 flat bars: the base is the 10 flat bars, not 15 bars of both.

        Without the expansion test the window keeps extending into the impulse (still
        inside the 25% bound) and `base_high` drifts up to the impulse high — making the
        reported breakout level wrong.
        """
        closes = list(range(50, 100, 2)) + [100] * 10
        c = find_consolidation(mk(closes), 5, 15, max_range_pct=0.25)
        assert c is not None
        assert c["days"] == 10, f"expected the 10 flat bars, got {c['days']}"
        assert c["range_pct"] < 0.05

    def test_none_when_frame_too_short(self):
        assert find_consolidation(mk([1, 2, 3]), 5, 15) is None

    def test_prefers_the_LONGEST_qualifying_window(self):
        """Not the tightest — that is degenerate and always returns min_days.

        12 flat bars after a wide swing: the answer must be the full flat stretch, not a
        5-bar slice of it. §2.1 wants 1-3 weeks of sideways action.
        """
        closes = [10, 30, 12, 28] + [20.0] * 12
        c = find_consolidation(mk(closes), 5, 12, max_range_pct=0.10)
        assert c["days"] == 12, f"expected the longest flat window, got {c['days']}"
        assert c["range_pct"] < 0.10

    def test_falls_back_to_tightest_when_nothing_qualifies(self):
        """Caller must get a real range number to reject on, not None."""
        closes = [10, 50, 12, 48, 15, 45, 18, 42, 20, 40]
        c = find_consolidation(mk(closes), 5, 9, max_range_pct=0.05)
        assert c is not None
        assert c["range_pct"] > 0.05


class TestAtrContraction:
    def test_below_one_when_range_tightens(self):
        wide = [100 + (5 if i % 2 else -5) for i in range(25)]
        tight = [100 + (0.2 if i % 2 else -0.2) for i in range(10)]
        v = atr_contraction(mk(wide + tight))
        assert v is not None and v < 1.0


class TestAscendingLows:
    def test_detects_higher_lows(self):
        closes = [10, 8, 12, 9, 14, 11, 16, 13, 18]
        lows = [c * 0.98 for c in closes]
        assert ascending_lows_count(mk(closes, lows=lows)) >= 2


class TestDropFromPeak:
    def test_measures_snapback_premise(self):
        # §4.5 — parabolic top then a hard break.
        closes = [10, 20, 40, 80, 100, 60, 45, 40]
        res = drop_from_peak(mk(closes), 8)
        assert res is not None
        drop, bars_since = res
        assert drop < -0.55
        assert bars_since == 3


class TestDistFromMa:
    def test_positive_when_extended(self):
        d = dist_from_ma(mk([10] * 20 + [20]), 20)
        assert d is not None and d > 0.5


class TestShakeout:
    def test_measures_open_to_low(self):
        assert shakeout_pct(100.0, 92.0) == pytest.approx(0.08)

    def test_none_on_bad_open(self):
        assert shakeout_pct(0.0, 5.0) is None
