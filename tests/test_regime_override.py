"""The --ignore-regime escape hatch (§1 gate).

The flag exists so you can see what the gate hid, for research. The whole risk of having
it is that its output later gets mistaken for something the system recommended — in the
report by a human, or in `data/candidates/*.json` by a factor study (§8.3). So most of
these tests pin the MARKING, not the running.
"""

from __future__ import annotations

import pytest

from tradez import cli, report
from tradez.candidates import Candidate
from tradez.config import load_config
from tradez.regime import GATED_SETUPS, Regime

GREEN = Regime("GREEN", "SPY", 750.0, 745.0, True, True, "2026-07-24", "both rising")
AMBER = Regime("AMBER", "SPY", 746.47, 746.15, False, True, "2026-07-24", "flattening")
RED = Regime("RED", "SPY", 742.54, 743.94, False, False, "2026-06-15", "below")


class Args:
    def __init__(self, **kw):
        self.__dict__.update(kw)


def mk(ticker="AAA", setup="breakout") -> Candidate:
    return Candidate(ticker=ticker, setup=setup, asof="2026-07-25", score=8.0)


def groups_of(*setups) -> dict[str, list]:
    return {s: [mk(f"T{i}", s)] for i, s in enumerate(setups)}


class TestWhenTheOverrideIsActive:
    def test_off_without_the_flag(self):
        assert cli._regime_override(Args(ignore_regime=False), AMBER) is False

    @pytest.mark.parametrize("r", [AMBER, RED])
    def test_on_when_the_gate_would_have_blocked(self, r):
        assert cli._regime_override(Args(ignore_regime=True), r) is True

    def test_off_in_a_green_regime(self):
        """Nothing to override. A run whose output is identical either way must not be
        labelled as though it took a risk — that would train you to ignore the label."""
        assert cli._regime_override(Args(ignore_regime=True), GREEN) is False

    def test_absent_attribute_is_not_an_error(self):
        """`regime` and `heat` never define the flag; the helper is shared."""
        assert cli._regime_override(Args(), AMBER) is False


class TestMarking:
    def test_gated_setups_are_flagged_and_marked(self):
        g = groups_of(*GATED_SETUPS)
        cli._mark_regime_override(g, AMBER, override=True)
        for setup in GATED_SETUPS:
            c = g[setup][0]
            assert c.metrics["regime_override"] is True
            assert c.metrics["regime_state_at_screen"] == "AMBER"
            assert any("RESEARCH ONLY" in f for f in c.flags)

    def test_parabolics_are_left_alone(self):
        """They are regime-agnostic (§1) — they would have run anyway, so marking them
        would misstate why they are on the page."""
        g = groups_of("breakout", "parabolic_short", "parabolic_long")
        cli._mark_regime_override(g, AMBER, override=True)
        for setup in ("parabolic_short", "parabolic_long"):
            c = g[setup][0]
            assert "regime_override" not in c.metrics
            assert c.flags == []

    def test_nothing_is_marked_when_the_override_is_off(self):
        g = groups_of(*GATED_SETUPS)
        cli._mark_regime_override(g, GREEN, override=False)
        for setup in GATED_SETUPS:
            assert g[setup][0].metrics == {}
            assert g[setup][0].flags == []

    def test_survives_the_json_round_trip(self):
        """The mark has to reach the research asset, not just the report."""
        g = groups_of("breakout")
        cli._mark_regime_override(g, RED, override=True)
        assert g["breakout"][0].as_dict()["metrics"]["regime_override"] is True


class TestReport:
    cfg = load_config()

    def render(self, groups, regime, override):
        return report.render("2026-07-25", "EOD batch", regime, groups, self.cfg,
                             None, regime_override=override)

    def test_override_banner_replaces_the_suppressed_note(self):
        text = self.render(groups_of("breakout"), AMBER, True)
        assert "REGIME OVERRIDE" in text
        assert "RESEARCH OUTPUT, not recommendations" in text
        assert "Long setups are suppressed" not in text

    def test_gated_headings_carry_the_marker(self):
        text = self.render(groups_of("breakout", "parabolic_long"), AMBER, True)
        breakout_head = next(ln for ln in text.splitlines() if ln.startswith("## Breakouts"))
        para_head = next(ln for ln in text.splitlines() if ln.startswith("## Parabolic Longs"))
        assert "RESEARCH ONLY" in breakout_head
        assert "RESEARCH ONLY" not in para_head

    def test_suppressed_note_advertises_the_flag(self):
        text = self.render(groups_of("parabolic_long"), AMBER, False)
        assert "Long setups are suppressed" in text
        assert "--ignore-regime" in text

    def test_green_run_mentions_neither(self):
        text = self.render(groups_of("breakout"), GREEN, False)
        assert "REGIME OVERRIDE" not in text
        assert "--ignore-regime" not in text


class TestOutputRouting:
    """An override run must never overwrite the day's real artifact.

    Design rule 4: `data/candidates/*.json` is the research asset. Flagging the candidates
    inside it is not enough — a `--ignore-regime` run (or a `--limit` smoke test) writing to
    `<date>-eod.json` destroys the gated run it replaced, and nothing keeps a second copy.
    """

    def test_override_writes_to_its_own_run(self):
        assert cli._run_names(True, "eod", "EOD batch") == ("eod-research", "EOD batch — RESEARCH")

    def test_normal_run_keeps_the_canonical_name(self):
        assert cli._run_names(False, "eod", "EOD batch") == ("eod", "EOD batch")

    def test_premarket_too(self):
        assert cli._run_names(True, "premarket", "pre-market")[0] == "premarket-research"


class TestParser:
    """Flag order independence — the property commit 11ff8f9 established for --asof.

    `tradez eod --ignore-regime` is what anyone actually types; both must work, because a
    flag that parses but is silently dropped is the worst outcome for this one.
    """

    def _parsed(self, monkeypatch, argv):
        seen = {}

        def capture(args):
            seen["args"] = args
            return 0

        monkeypatch.setattr(cli, "cmd_eod", capture)
        cli.main(argv)
        return seen["args"]

    def test_flag_after_subcommand(self, monkeypatch):
        assert self._parsed(monkeypatch, ["eod", "--ignore-regime"]).ignore_regime is True

    def test_flag_before_subcommand(self, monkeypatch):
        assert self._parsed(monkeypatch, ["--ignore-regime", "eod"]).ignore_regime is True

    def test_defaults_to_false(self, monkeypatch):
        assert not self._parsed(monkeypatch, ["eod"]).ignore_regime

    @pytest.mark.parametrize("cmd", ["regime", "heat"])
    def test_rejected_where_it_would_do_nothing(self, cmd, capsys):
        """Offering the flag on a command that cannot act on it invites the belief that
        `tradez regime --ignore-regime` changes something. It does not exist there."""
        with pytest.raises(SystemExit):
            cli.main([cmd, "--ignore-regime"])
