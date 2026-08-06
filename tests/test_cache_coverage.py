"""Cache coverage tests.

These lock in two bugs found during verification, both of which would have silently
corrupted the replay harness while looking like they worked:

  1. The cache was keyed by ticker with no record of which DATE RANGE was fetched, so a
     later request for a wider range was served the earlier, narrower frame.
  2. Coverage is tracked as a union (min start, max end), but writes overwrote the file
     with only the latest frame — making the union a lie and truncating history at the
     end, which is exactly where every screen looks.
"""

from __future__ import annotations

from datetime import date

import pandas as pd
import pytest

from tradez.data import cache


@pytest.fixture(autouse=True)
def isolated_cache(tmp_path, monkeypatch):
    monkeypatch.setattr(cache, "cache_dir", lambda: tmp_path)
    yield


def mk(start: str, periods: int) -> pd.DataFrame:
    idx = pd.date_range(start, periods=periods, freq="B")
    return pd.DataFrame(
        {"Open": 1.0, "High": 1.0, "Low": 1.0, "Close": 1.0, "Volume": 100},
        index=idx,
    )


class TestCoverage:
    def test_miss_when_nothing_cached(self):
        assert not cache.bars_fresh("AAA", date(2024, 1, 1), date(2024, 6, 1))

    def test_hit_only_when_range_is_covered(self):
        cache.write_bars("AAA", mk("2024-01-01", 100))
        cache.record_coverage("AAA", date(2024, 1, 1), date(2024, 6, 1))

        assert cache.bars_fresh("AAA", date(2024, 2, 1), date(2024, 5, 1))
        # End beyond coverage must MISS — this is bug #1.
        assert not cache.bars_fresh("AAA", date(2024, 2, 1), date(2024, 9, 1))
        # Start before coverage must MISS.
        assert not cache.bars_fresh("AAA", date(2023, 6, 1), date(2024, 5, 1))

    def test_overlapping_ranges_are_unioned(self):
        cache.write_bars("AAA", mk("2024-01-01", 120))
        cache.record_coverage("AAA", date(2024, 3, 1), date(2024, 6, 1))
        cache.record_coverage("AAA", date(2024, 1, 1), date(2024, 4, 1))
        assert cache.bars_fresh("AAA", date(2024, 1, 15), date(2024, 5, 15))

    def test_disjoint_ranges_are_not_unioned(self):
        """Unioning a gap would report a hit for a frame with a hole in the middle."""
        cache.write_bars("AAA", mk("2024-01-01", 200))
        cache.record_coverage("AAA", date(2024, 1, 1), date(2024, 2, 1))
        cache.record_coverage("AAA", date(2024, 5, 1), date(2024, 6, 1))
        assert not cache.bars_fresh("AAA", date(2024, 1, 15), date(2024, 5, 15))
        assert cache.bars_fresh("AAA", date(2024, 5, 2), date(2024, 5, 30))


class TestCoverageIsNotAWish:
    """TRAD-1. Coverage used to record the range REQUESTED, unconditionally.

    A fetch that came back two sessions short was therefore filed as full coverage
    through the requested date. `bars_fresh` then reported a hit for twelve hours, and
    every screen scored stale bars while the report header displayed today's date. In the
    field this hit 5,199 of 5,651 tickers and cost a +29% episodic pivot.
    """

    def test_short_fetch_does_not_claim_the_requested_range(self):
        cache.write_bars("AAA", mk("2024-01-01", 20))  # ends 2024-01-26
        cache.record_coverage(
            "AAA", date(2024, 1, 1), date(2024, 3, 1),
            actual_end=date(2024, 1, 26), expected_end=date(2024, 3, 1),
        )
        # The request must NOT be honoured — the data never arrived.
        assert not cache.bars_fresh("AAA", date(2024, 1, 1), date(2024, 3, 1))
        assert cache.bars_fresh("AAA", date(2024, 1, 1), date(2024, 1, 26))

    def test_full_fetch_still_claims_the_requested_range(self):
        """The request IS right when the data reached the last real session.

        Requesting `end=today` before the close legitimately returns yesterday's last bar.
        Recording only the last bar there would force a refetch of the entire universe on
        every single run.
        """
        cache.write_bars("AAA", mk("2024-01-01", 20))  # ends 2024-01-26
        cache.record_coverage(
            "AAA", date(2024, 1, 1), date(2024, 1, 29),
            actual_end=date(2024, 1, 26), expected_end=date(2024, 1, 26),
        )
        assert cache.bars_fresh("AAA", date(2024, 1, 1), date(2024, 1, 29))

    def test_legacy_callers_without_actual_end_are_unchanged(self):
        cache.write_bars("AAA", mk("2024-01-01", 20))
        cache.record_coverage("AAA", date(2024, 1, 1), date(2024, 3, 1))
        assert cache.bars_fresh("AAA", date(2024, 1, 1), date(2024, 3, 1))

    def test_the_exact_field_sequence(self):
        """Two runs, the second short — the second must not inherit the first's claim."""
        cache.write_bars("AAA", mk("2024-01-01", 30))
        cache.record_coverage(
            "AAA", date(2024, 1, 1), date(2024, 2, 9),
            actual_end=date(2024, 2, 9), expected_end=date(2024, 2, 9),
        )
        assert cache.bars_fresh("AAA", date(2024, 1, 1), date(2024, 2, 9))

        # Next session: requested one day further, feed came back short.
        cache.record_coverage(
            "AAA", date(2024, 1, 1), date(2024, 2, 12),
            actual_end=date(2024, 2, 9), expected_end=date(2024, 2, 12),
        )
        assert not cache.bars_fresh("AAA", date(2024, 1, 1), date(2024, 2, 12))


class TestMergeOnWrite:
    def test_narrower_write_does_not_truncate(self):
        """Bug #2: the exact sequence that broke the LAES day-count test."""
        cache.write_bars("AAA", mk("2024-01-01", 60))  # through ~2024-03-22
        wide_end = cache.read_bars("AAA").index.max()

        cache.write_bars("AAA", mk("2024-01-01", 30))  # a narrower refetch
        after = cache.read_bars("AAA")

        assert after.index.max() == wide_end, "narrower write truncated the cached history"
        assert len(after) == 60

    def test_merge_dedupes_and_sorts(self):
        cache.write_bars("AAA", mk("2024-02-01", 20))
        cache.write_bars("AAA", mk("2024-01-01", 40))
        df = cache.read_bars("AAA")
        assert df.index.is_monotonic_increasing
        assert not df.index.duplicated().any()

    def test_later_write_wins_on_overlap(self):
        cache.write_bars("AAA", mk("2024-01-01", 10))
        newer = mk("2024-01-01", 10)
        newer["Close"] = 99.0
        cache.write_bars("AAA", newer)
        assert (cache.read_bars("AAA")["Close"] == 99.0).all()


class TestSlowFields:
    def test_falls_back_to_the_newest_older_snapshot(self):
        """A Monday morning must be able to use Friday's float/short-interest snapshot."""
        cache.write_slow(date(2024, 1, 5), {"AAA": {"market_cap": 1e9}})
        got = cache.read_slow(date(2024, 1, 8))
        assert got["AAA"]["market_cap"] == 1e9

    def test_does_not_use_a_future_snapshot(self):
        """Critical for replay: never read data from after the as-of date."""
        cache.write_slow(date(2024, 6, 1), {"AAA": {"market_cap": 1e9}})
        assert cache.read_slow(date(2024, 1, 1)) == {}


class TestNoLookahead:
    """The most dangerous bug class for replay: a run with --asof in the past silently
    computing off future bars, while looking completely normal.

    The cache MERGES fetches, so a frame cached to today extends well past an earlier
    as-of date. The provider must clip to the requested window."""

    def test_clip_removes_future_bars(self):
        from datetime import date as _d

        from tradez.data.yfinance_provider import _clip

        df = mk("2024-01-01", 250)  # ~2024-01-01 .. 2024-12-13
        clipped = _clip(df, _d(2024, 1, 1), _d(2024, 3, 1))
        assert clipped.index.max() <= pd.Timestamp("2024-03-01")
        assert len(clipped) < len(df)

    def test_clip_removes_bars_before_start(self):
        from datetime import date as _d

        from tradez.data.yfinance_provider import _clip

        clipped = _clip(mk("2024-01-01", 250), _d(2024, 6, 1), _d(2024, 12, 31))
        assert clipped.index.min() >= pd.Timestamp("2024-06-01")
