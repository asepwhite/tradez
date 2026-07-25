"""Earnings timing normalisation.

Yahoo's `Timing` column only carries BMO/AMC for UPCOMING earnings; once reported it
becomes "TAS"/"TNS". Filtering on the column alone silently emptied the BMO/AMC split for
every historical date — the screen returned zero EP candidates while looking like a clean
run. Timing is therefore derived from the event timestamp, with the column as a cross-check.
"""

from __future__ import annotations

from datetime import date

import pandas as pd

from tradez.data.base import EarningsEvent
from tradez.data.yfinance_provider import _timing
from tradez.screens.ep import earnings_universe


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


class TestWindowFilter:
    def _ev(self, t, timing):
        return EarningsEvent(ticker=t, when=pd.Timestamp("2024-03-01"), timing=timing)

    def test_splits_bmo_and_amc(self):
        evs = [self._ev("A", "AMC"), self._ev("B", "BMO"), self._ev("C", "AMC")]
        assert {e.ticker for e in earnings_universe(evs, date(2024, 3, 1), "amc")} == {"A", "C"}
        assert {e.ticker for e in earnings_universe(evs, date(2024, 3, 1), "bmo")} == {"B"}

    def test_unknown_timing_lands_in_the_eod_window(self):
        """Dropping unknowns would empty a replay screen while looking like a clean result."""
        evs = [self._ev("A", "AMC"), self._ev("U", None)]
        amc = {e.ticker for e in earnings_universe(evs, date(2024, 3, 1), "amc")}
        assert amc == {"A", "U"}
        # ...but must not pollute the morning window, which has a real BMO signal.
        assert {e.ticker for e in earnings_universe(evs, date(2024, 3, 1), "bmo")} == set()

    def test_both_returns_everything(self):
        evs = [self._ev("A", "AMC"), self._ev("U", None)]
        assert len(earnings_universe(evs, date(2024, 3, 1), "both")) == 2
