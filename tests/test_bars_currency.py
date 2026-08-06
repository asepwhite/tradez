"""Sessions, and the refusal to screen stale bars — TRAD-1.

The failure this locks down had no symptom. The 2026-08-04 run printed a clean banner,
reported 2,463 screened names and 83 candidates, and wrote a report headed `2026-08-04` —
all of it computed from bars that stopped on 2026-07-31. The only tell anywhere in the
output was `regime.asof: 2026-07-31` buried in the JSON.

So the tests here are about the two things that make that impossible to repeat: knowing
what the last session actually was, and refusing to produce a report when the bars cannot
reach it.
"""

from __future__ import annotations

from datetime import date

import pandas as pd
import pytest

from tradez import cli, sessions


def frame(dates: list[str]) -> pd.DataFrame:
    idx = pd.DatetimeIndex([pd.Timestamp(d) for d in dates])
    return pd.DataFrame(
        {"Open": 1.0, "High": 1.0, "Low": 1.0, "Close": 1.0, "Volume": 100}, index=idx
    )


# The real thing: 2026-08-01 and 08-02 are a weekend.
TRADING = ["2026-07-29", "2026-07-30", "2026-07-31", "2026-08-03", "2026-08-04"]


class TestSessions:
    def test_reads_the_calendar_off_the_index_frame(self):
        assert sessions.sessions_from_bars(frame(TRADING)) == [
            date(2026, 7, 29), date(2026, 7, 30), date(2026, 7, 31),
            date(2026, 8, 3), date(2026, 8, 4),
        ]

    def test_empty_frame_yields_no_sessions(self):
        assert sessions.sessions_from_bars(None) == []
        assert sessions.sessions_from_bars(pd.DataFrame()) == []

    def test_last_session_on_a_trading_day_is_that_day(self):
        s = sessions.sessions_from_bars(frame(TRADING))
        assert sessions.last_session(s, date(2026, 8, 4)) == date(2026, 8, 4)

    def test_last_session_over_a_weekend(self):
        s = sessions.sessions_from_bars(frame(TRADING))
        assert sessions.last_session(s, date(2026, 8, 2)) == date(2026, 7, 31)

    def test_previous_session_crosses_the_weekend(self):
        """`asof - 1 day` is wrong every Monday. This is what lets the pre-market window
        pick up Friday's after-close reporters."""
        s = sessions.sessions_from_bars(frame(TRADING))
        assert sessions.previous_session(s, date(2026, 8, 3)) == date(2026, 7, 31)

    def test_previous_session_of_the_earliest_known_is_none(self):
        s = sessions.sessions_from_bars(frame(TRADING))
        assert sessions.previous_session(s, date(2026, 7, 29)) is None

    def test_previous_session_on_a_live_morning_is_the_last_settled_one(self):
        """The case that is off by one if you measure back from the last SETTLED session
        instead of from `asof`.

        At 07:30 on 2026-08-05 the reference frame ends 2026-08-04, because today has not
        traded. The reporters whose gap opens THIS morning are 2026-08-04's after-close
        names — measuring back from 08-04 would reach 08-03 and screen the wrong night.
        """
        s = sessions.sessions_from_bars(frame(TRADING))  # ends 2026-08-04
        assert sessions.last_session(s, date(2026, 8, 5)) == date(2026, 8, 4)
        assert sessions.previous_session(s, date(2026, 8, 5)) == date(2026, 8, 4)

    def test_previous_session_in_replay_is_the_day_before_asof(self):
        """And the same expression must still be right when `asof` HAS settled."""
        s = sessions.sessions_from_bars(frame(TRADING))
        assert sessions.previous_session(s, date(2026, 8, 4)) == date(2026, 8, 3)


class TestBarsAsof:
    def test_uses_the_mode_not_the_max(self):
        """One name that happens to be current must not vouch for a stale universe."""
        bars = {
            "A": frame(TRADING[:3]),
            "B": frame(TRADING[:3]),
            "C": frame(TRADING[:3]),
            "FRESH": frame(TRADING),
        }
        assert cli._bars_asof(bars) == date(2026, 7, 31)

    def test_uses_the_mode_not_the_min(self):
        """A handful of delisted or halted names must not condemn a healthy universe."""
        bars = {
            "DEAD": frame(["2026-01-05"]),
            "A": frame(TRADING),
            "B": frame(TRADING),
            "C": frame(TRADING),
        }
        assert cli._bars_asof(bars) == date(2026, 8, 4)

    def test_empty_universe(self):
        assert cli._bars_asof({}) is None
        assert cli._bars_asof({"A": pd.DataFrame()}) is None

    def test_short_names_lists_every_name_behind(self):
        bars = {"A": frame(TRADING), "B": frame(TRADING[:2]), "C": pd.DataFrame()}
        assert set(cli._short_names(bars, date(2026, 8, 4))) == {"B", "C"}


class FakeProvider:
    """Returns a fixed frame, and records whether a refetch was forced."""

    def __init__(self, dates, dates_on_refresh=None):
        self.dates = dates
        self.dates_on_refresh = dates_on_refresh
        self.refresh_calls = 0

    def daily_bars(self, tickers, start, end, refresh=False, expected_end=None):
        if refresh:
            self.refresh_calls += 1
            if self.dates_on_refresh is not None:
                return {t: frame(self.dates_on_refresh) for t in tickers}
        return {t: frame(self.dates) for t in tickers}


class TestStaleBarsGate:
    def test_current_bars_pass_through(self):
        p = FakeProvider(TRADING)
        bars = cli._load_bars_current(p, ["A", "B"], date(2026, 8, 4), date(2026, 8, 4))
        assert set(bars) == {"A", "B"}
        assert p.refresh_calls == 0

    def test_stale_bars_trigger_a_forced_refetch_and_recover(self):
        p = FakeProvider(TRADING[:3], dates_on_refresh=TRADING)
        bars = cli._load_bars_current(p, ["A", "B"], date(2026, 8, 4), date(2026, 8, 4))
        assert p.refresh_calls == 1
        assert cli._bars_asof(bars) == date(2026, 8, 4)

    def test_stale_bars_that_survive_a_refetch_abort(self):
        """The 2026-08-04 scenario. Producing a report here is worse than producing none:
        it carries today's date over two-session-old numbers and nobody can tell."""
        p = FakeProvider(TRADING[:3], dates_on_refresh=TRADING[:3])
        with pytest.raises(cli.StaleBars) as exc:
            cli._load_bars_current(p, ["A", "B"], date(2026, 8, 4), date(2026, 8, 4))
        assert "2026-07-31" in str(exc.value)
        assert "2026-08-04" in str(exc.value)

    def test_no_expected_session_means_no_gate(self):
        """If the reference frame could not be fetched there is nothing to compare to.
        Do not invent a session and abort on it."""
        p = FakeProvider(TRADING[:3])
        bars = cli._load_bars_current(p, ["A"], date(2026, 8, 4), None)
        assert set(bars) == {"A"}
        assert p.refresh_calls == 0
