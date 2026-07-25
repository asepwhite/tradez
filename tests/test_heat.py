"""Portfolio heat (§8.1).

Give-back heat is the number the source material never tracks and is the mechanism of the
Nov 2021 drawdown: the R framework measures risk at ENTRY and then stops measuring, so a
winner trailing a moving average can have several times its original 1R exposed with
nothing recording it.

Shorts invert every stop comparison — a short's initial stop sits ABOVE entry, and the
long-only test read that as "at breakeven" and reported zero risk.
"""

from __future__ import annotations

from tradez.heat import Position


def long_pos(**kw):
    base = dict(ticker="L", setup="breakout", shares=100, entry=50.0, stop=47.5, last=52.0)
    return Position(**{**base, **kw})


def short_pos(**kw):
    base = dict(ticker="S", setup="parabolic_short", shares=100, entry=40.0, stop=42.0, last=38.0)
    return Position(**{**base, **kw})


class TestDirection:
    def test_inferred_from_setup(self):
        assert short_pos().is_short
        assert not long_pos().is_short

    def test_explicit_overrides_setup(self):
        assert Position("X", "custom", 10, 1, 1, 1, direction="short").is_short
        assert not Position("X", "parabolic_short", 10, 1, 1, 1, direction="long").is_short


class TestLong:
    def test_initial_stop_is_entry_risk(self):
        p = long_pos()
        assert p.entry_risk == 250.0  # (50 - 47.5) * 100
        assert p.giveback == 0.0

    def test_breakeven_stop_converts_risk_into_giveback(self):
        p = long_pos(stop=50.0, last=65.0)
        assert p.entry_risk == 0.0
        assert p.giveback == 1500.0  # (65 - 50) * 100

    def test_giveback_can_dwarf_the_original_1R(self):
        """The whole point of §8.1: a 15R winner has far more exposed than 1R."""
        p = long_pos(entry=50.0, stop=130.0, last=150.0, shares=200)
        assert p.entry_risk == 0.0
        assert p.giveback == 4000.0  # 8x an original $500 1R


class TestShort:
    def test_initial_stop_above_entry_is_real_risk(self):
        """Regression: the long-only logic reported $0 here."""
        p = short_pos()
        assert p.entry_risk == 200.0  # (42 - 40) * 100
        assert p.giveback == 0.0

    def test_trailing_stop_below_entry_is_giveback(self):
        p = short_pos(stop=39.0, last=30.0)
        assert p.entry_risk == 0.0
        assert p.giveback == 900.0  # (39 - 30) * 100

    def test_open_profit_sign(self):
        assert short_pos().open_profit == 200.0  # fell from 40 to 38
        assert short_pos(last=45.0).open_profit == -500.0

    def test_gross_exposure_is_absolute(self):
        assert short_pos().market_value == 3800.0
