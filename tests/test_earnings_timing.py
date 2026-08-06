"""Earnings timing normalisation.

Yahoo's `Timing` column only carries BMO/AMC for UPCOMING earnings; once reported it
becomes "TAS"/"TNS". Filtering on the column alone silently emptied the BMO/AMC split for
every historical date — the screen returned zero EP candidates while looking like a clean
run. Timing is therefore derived from the event timestamp, with the column as a cross-check.
"""

from __future__ import annotations

from datetime import date

import pandas as pd
import pytest

from tradez.data.base import EarningsEvent
from tradez.data.yfinance_provider import _timing
from tradez.screens.ep import earnings_universe, event_session


class TestTimingFromColumn:
    def test_explicit_values_are_trusted(self):
        assert _timing("BMO", None) == "BMO"
        assert _timing("AMC", None) == "AMC"
        assert _timing("amc", None) == "AMC"


class TestTimingFromTimestamp:
    # Yahoo stamps real wall-clock times rather than a fixed UTC offset, so the same ET
    # hour has a different UTC time in summer and winter. Both must resolve identically.

    def test_after_close_summer(self):
        # EDT is UTC-4: 20:00 UTC = 16:00 ET
        assert _timing("TAS", pd.Timestamp("2024-07-01 20:00:00+00:00")) == "AMC"

    def test_after_close_winter(self):
        # EST is UTC-5: 21:00 UTC = 16:00 ET
        assert _timing("TAS", pd.Timestamp("2024-01-10 21:00:00+00:00")) == "AMC"

    def test_late_evening_release_is_still_amc(self):
        # Observed in real data: 00:00 UTC maps to 19:00-20:00 ET the previous day.
        assert _timing("TNS", pd.Timestamp("2024-01-25 00:00:00+00:00")) == "AMC"

    def test_before_open_summer(self):
        # 12:30 UTC = 08:30 EDT
        assert _timing("TAS", pd.Timestamp("2024-07-01 12:30:00+00:00")) == "BMO"

    def test_before_open_winter(self):
        # 13:30 UTC = 08:30 EST
        assert _timing("TAS", pd.Timestamp("2024-01-10 13:30:00+00:00")) == "BMO"

    def test_intraday_is_unknown_not_guessed(self):
        # 18:00 UTC = 14:00 EDT = mid-session. Better unknown than wrong.
        assert _timing("TNS", pd.Timestamp("2024-07-01 18:00:00+00:00")) is None

    def test_naive_timestamp_treated_as_utc(self):
        assert _timing("TAS", pd.Timestamp("2024-07-01 20:00:00")) == "AMC"

    def test_no_timestamp_and_no_column(self):
        assert _timing(None, None) is None


class TestEventSession:
    """The session an event belongs to is an ET question, never a UTC one."""

    def test_late_evening_release_belongs_to_the_previous_calendar_day(self):
        # 00:00 UTC on the 25th is 19:00 ET on the 24th — the AMC report of the 24th.
        ev = EarningsEvent(ticker="A", when=pd.Timestamp("2024-01-25 00:00:00+00:00"))
        assert event_session(ev) == date(2024, 1, 24)

    def test_after_close_release(self):
        ev = EarningsEvent(ticker="A", when=pd.Timestamp("2024-07-01 20:00:00+00:00"))
        assert event_session(ev) == date(2024, 7, 1)

    def test_before_open_release(self):
        ev = EarningsEvent(ticker="A", when=pd.Timestamp("2024-07-01 12:30:00+00:00"))
        assert event_session(ev) == date(2024, 7, 1)


class TestWindowFilter:
    """The window is about WHEN THE GAP IS OBSERVABLE, not about the timing column.

    TRAD-1: PLTR reported AMC on 2026-08-03 and gapped +15.5% on 2026-08-04. The
    2026-08-04 pre-market run screened only that morning's BMO names, so the whole point
    of the setup — the gap — was never looked at on the one morning it was tradeable.
    """

    def _ev(self, t, timing, when):
        # 14:00 UTC = 10:00 ET, so the ET session is the calendar day given.
        return EarningsEvent(ticker=t, when=pd.Timestamp(f"{when} 14:00:00+00:00"),
                             timing=timing)

    def test_premarket_takes_yesterdays_after_close_reporters(self):
        """The PLTR case, reduced."""
        evs = [self._ev("PLTR", "AMC", "2026-08-03"), self._ev("B", "BMO", "2026-08-04")]
        got = earnings_universe(evs, date(2026, 8, 4), "premarket",
                                prev_session=date(2026, 8, 3))
        assert {e.ticker for e in got} == {"PLTR", "B"}

    def test_premarket_excludes_tonights_reporters(self):
        """An AMC name reporting TONIGHT has no gap this morning — it is not a candidate."""
        evs = [self._ev("TONIGHT", "AMC", "2026-08-04")]
        got = earnings_universe(evs, date(2026, 8, 4), "premarket",
                                prev_session=date(2026, 8, 3))
        assert got == []

    def test_premarket_excludes_stale_reporters(self):
        """Two sessions ago is not this morning's gap. The old filter had no date test
        at all, which is why the 2026-07-31 run surfaced 2026-07-30's reporters."""
        evs = [self._ev("OLD", "AMC", "2026-07-29"), self._ev("OLDER", "BMO", "2026-07-30")]
        got = earnings_universe(evs, date(2026, 7, 31), "premarket",
                                prev_session=date(2026, 7, 30))
        assert got == []

    def test_premarket_reaches_back_across_a_weekend(self):
        """Monday's previous session is Friday, not Sunday."""
        evs = [self._ev("FRI", "AMC", "2026-08-07")]  # Friday
        got = earnings_universe(evs, date(2026, 8, 10), "premarket",
                                prev_session=date(2026, 8, 7))
        assert {e.ticker for e in got} == {"FRI"}

    def test_pending_is_tonights_after_close_reporters(self):
        evs = [
            self._ev("TONIGHT", "AMC", "2026-08-04"),
            self._ev("YESTERDAY", "AMC", "2026-08-03"),
            self._ev("BMO_TODAY", "BMO", "2026-08-04"),
        ]
        got = earnings_universe(evs, date(2026, 8, 4), "pending")
        assert {e.ticker for e in got} == {"TONIGHT"}

    def test_unknown_timing_rides_with_the_after_close_set(self):
        """Yahoo only publishes BMO/AMC for UPCOMING earnings, so a replay sees unknown
        timing for everything. Dropping those empties the screen while looking clean."""
        evs = [self._ev("U", None, "2026-08-03")]
        pre = earnings_universe(evs, date(2026, 8, 4), "premarket",
                                prev_session=date(2026, 8, 3))
        assert {e.ticker for e in pre} == {"U"}

        evs_tonight = [self._ev("V", None, "2026-08-04")]
        assert {e.ticker for e in earnings_universe(evs_tonight, date(2026, 8, 4), "pending")} \
            == {"V"}

    def test_bmo_is_not_swept_into_pending(self):
        evs = [self._ev("B", "BMO", "2026-08-04")]
        assert earnings_universe(evs, date(2026, 8, 4), "pending") == []

    def test_both_returns_everything(self):
        evs = [self._ev("A", "AMC", "2026-08-03"), self._ev("U", None, "2026-08-01")]
        assert len(earnings_universe(evs, date(2026, 8, 4), "both")) == 2

    def test_unknown_window_is_an_error_not_an_empty_list(self):
        """A typo'd window must not look like 'no candidates today' — which is this
        screen's expected output most days, so nobody would ever question it."""
        with pytest.raises(ValueError):
            earnings_universe([], date(2026, 8, 4), "amc")
