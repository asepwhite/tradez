"""CLI entrypoint.

  tradez eod                 the 5:30pm ET batch (cron, unattended)
  tradez premarket           the 7:30am ET pass
  tradez regime              just the master switch
  tradez heat                portfolio heat (§8.1)

`--asof` makes every command a pure function of (universe, date), which is what keeps the
replay harness a thin wrapper rather than a refactor.
"""

from __future__ import annotations

import argparse
import sys
from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo

import pandas as pd

from . import candidates as cand_mod
from . import regime as regime_mod
from . import report as report_mod
from . import sessions as sess_mod
from .config import load_config, repo_root
from .data import cache
from .data.yfinance_provider import YFinanceProvider
from .regime import GATED_SETUPS
from .screens import breakout, ep, parabolic
from .universe import apply_liquidity_filters, base_universe

ET = ZoneInfo("America/New_York")
_OVERRIDE_LOG = " — RESEARCH ONLY, §1 gate overridden"


class StaleBars(RuntimeError):
    """Bars do not reach the session they are supposed to. Refuse to screen."""


def _log(msg: str) -> None:
    print(msg, file=sys.stderr, flush=True)


def _load_bars(provider, tickers, asof: date, lookback_days: int = 400, **kw):
    return provider.daily_bars(
        tickers, asof - timedelta(days=lookback_days), asof, **kw
    )


def _reference_frame(cfg: dict, asof: date, lookback_days: int = 400):
    """Index bars fetched WITHOUT the cache — the session calendar and the regime.

    Deliberately uncached. Both the trading calendar and the §1 gate are derived from this
    frame, and reading either through the cache whose staleness they exist to detect is
    circular: the 2026-08-04 run reported `regime.asof: 2026-07-31` in its own output and
    nobody caught it, because there was nothing to compare it against (TRAD-1).

    One extra network call per run buys a calendar that handles holidays for free and a
    regime that cannot silently be four days old.
    """
    idx = cfg["regime"]["index"]
    fresh = YFinanceProvider(use_cache=False)
    return fresh.daily_bars([idx], asof - timedelta(days=lookback_days), asof).get(idx)


def _bars_asof(bars: dict) -> date | None:
    """The date the bulk of a universe's bars actually reach.

    The MODE, not the max or the min. Individual names are legitimately short — halted,
    delisted, freshly listed — and a handful of those must not look like a stale feed. But
    when the majority of a 5,000-name universe agrees on a date earlier than the last
    session, the feed is behind, and that is the signature worth aborting on.
    """
    counts: dict[date, int] = {}
    for df in bars.values():
        if df is None or df.empty:
            continue
        try:
            d = pd.Timestamp(df.index[-1]).tz_localize(None).date()
        except (TypeError, AttributeError):
            d = pd.Timestamp(df.index[-1]).date()
        counts[d] = counts.get(d, 0) + 1
    return max(counts, key=counts.get) if counts else None


def _short_names(bars: dict, expected: date) -> list[str]:
    out = []
    for t, df in bars.items():
        if df is None or df.empty:
            out.append(t)
            continue
        try:
            d = pd.Timestamp(df.index[-1]).tz_localize(None).date()
        except (TypeError, AttributeError):
            d = pd.Timestamp(df.index[-1]).date()
        if d < expected:
            out.append(t)
    return out


def _load_bars_current(provider, tickers, asof: date, expected: date | None,
                       lookback_days: int = 400, label: str = "universe",
                       refresh_all: bool = False):
    """Load bars and refuse to hand back a stale universe.

    One forced refetch first — the cheap fix for a poisoned cache — then abort if the bulk
    of the universe still cannot reach `expected`. Screening two-session-old bars while
    the report header says today's date is worse than producing nothing: it ran unnoticed
    for two days and cost the PLTR EP (TRAD-1).
    """
    bars = _load_bars(provider, tickers, asof, lookback_days,
                      refresh=refresh_all, expected_end=expected)
    if expected is None:
        return bars

    got = _bars_asof(bars)
    if got is not None and got >= expected:
        return bars

    short = _short_names(bars, expected)
    _log(f"  {label}: bars reach {got}, expected {expected} — "
         f"forcing refetch of {len(short)} names")
    bars.update(
        _load_bars(provider, short, asof, lookback_days, refresh=True, expected_end=expected)
    )

    got = _bars_asof(bars)
    if got is not None and got >= expected:
        _log(f"  {label}: refetch recovered bars through {got}")
        return bars

    still = len(_short_names(bars, expected))
    raise StaleBars(
        f"{label} bars reach {got} but the last session on or before {asof} is "
        f"{expected} — {still}/{len(bars)} tickers short after a forced refetch. "
        "Refusing to screen: the report would carry today's date over stale bars, which "
        "is how the PLTR episodic pivot was missed (TRAD-1). "
        "Try again shortly, or reset with: "
        "rm -rf data/cache/bars data/cache/bars_meta.json"
    )


def _write_report(text: str, asof: date, run: str) -> "object":
    d = repo_root() / "data" / "reports"
    d.mkdir(parents=True, exist_ok=True)
    p = d / f"{asof.isoformat()}-{run}.md"
    p.write_text(text)
    return p


def cmd_regime(args) -> int:
    cfg = load_config(args.config)
    asof = args.asof or date.today()
    r = regime_mod.assess(_reference_frame(cfg, asof), cfg, asof)
    print(r.banner())
    return 0


def cmd_eod(args) -> int:
    """EOD batch. Script only — no LLM. Runs unattended at ~04:30 local."""
    cfg = load_config(args.config)
    asof = args.asof or date.today()
    provider = YFinanceProvider()

    ref = _reference_frame(cfg, asof)
    sessions = sess_mod.sessions_from_bars(ref)
    expected = sess_mod.last_session(sessions, asof)
    r = regime_mod.assess(ref, cfg, asof)
    _log(r.banner())
    _log(f"last session on or before {asof}: {expected}")

    tickers = base_universe()
    if args.limit:
        tickers = tickers[: args.limit]
    _log(f"universe: {len(tickers)} symbols")

    try:
        bars = _load_bars_current(provider, tickers, asof, expected,
                                  refresh_all=args.refresh_bars)
    except StaleBars as exc:
        _log(f"❌ {exc}")
        return 2
    _log(f"bars fetched: {len(bars)} (through {_bars_asof(bars)})")

    # Cheap filters first, so the expensive cap lookup only touches survivors.
    bars, rejected, _ = apply_liquidity_filters(bars, cfg)
    caps = _market_caps(provider, asof, list(bars))
    bars, rejected2, cap_unknown = apply_liquidity_filters(bars, cfg, caps)
    rejected |= {k: v for k, v in rejected2.items() if v}
    _log(f"after filters: {len(bars)} (rejected {rejected})")
    if cap_unknown:
        _log(f"  cap unknown for {len(cap_unknown)} names — kept and flagged, not rejected")

    groups: dict[str, list] = {}
    override = _regime_override(args, r)
    run_longs = r.longs_allowed or override

    if run_longs:
        groups["breakout"] = breakout.run(bars, cfg, asof.isoformat())
        _log(f"breakouts: {len(groups['breakout'])}{_OVERRIDE_LOG if override else ''}")
    else:
        _log("breakouts SUPPRESSED — regime not GREEN (§1)")

    shorts, longs = parabolic.run(bars, caps, cfg, asof.isoformat())
    groups["parabolic_short"], groups["parabolic_long"] = shorts, longs
    _log(f"parabolic: {len(shorts)} short / {len(longs)} long")

    # Tonight's after-close reporters — the dossier queue, NOT candidates (§3.3).
    #
    # These have not reported yet, so no gap exists and none can be screened for. They are
    # surfaced with the gap criteria unscored so the evening's /ep-dossier work has
    # targets; the gap itself is judged tomorrow pre-market, which is the first moment it
    # is observable. Gating them on a gap is what kept this group empty forever (TRAD-1).
    if run_longs:
        groups["ep_pending"] = _run_ep(
            provider, bars, cfg, asof, window="pending", now_et=None,
            sessions=sessions, expected=expected,
        )
        _log(f"EP pending (reports after tonight's close): {len(groups['ep_pending'])}"
             f"{_OVERRIDE_LOG if override else ''}")

    _mark_regime_override(groups, r, override)
    stats = {
        "universe": len(tickers),
        "screened": len(bars),
        "bars_asof": str(_bars_asof(bars)),
        "expected_session": str(expected),
        "cap_floor_usd": cfg["universe"].get("min_market_cap"),
        "provider": "yfinance",
    }
    if override:
        stats["regime_override"] = f"ON — long setups are research output, regime was {r.state}"
    flat = [c for v in groups.values() for c in v]
    _annotate_caps(flat, caps, cap_unknown, cfg)
    run, label = _run_names(override, "eod", "EOD batch", limited=bool(args.limit))
    jpath = cand_mod.save(asof, run, r.as_dict(), flat, cfg, stats)
    text = report_mod.render(asof.isoformat(), label, r, groups, cfg, stats,
                             regime_override=override)
    rpath = _write_report(text, asof, run)
    _log(f"wrote {jpath}  and  {rpath}")
    if not args.quiet:
        print(text)
    return 0


def cmd_premarket(args) -> int:
    """The 7:30am ET pass — every name whose gap opens this morning.

    That is the previous session's after-close reporters PLUS this morning's before-open
    reporters. The after-close half is the half that matters: an AMC release is known the
    night before, but its GAP does not exist until now, and the gap is a hard criterion.
    Screening only BMO names here is what missed PLTR (+29% on 2026-08-04, reported AMC
    the previous evening) — see TRAD-1.
    """
    cfg = load_config(args.config)
    asof = args.asof or date.today()
    provider = YFinanceProvider()

    ref = _reference_frame(cfg, asof)
    sessions = sess_mod.sessions_from_bars(ref)
    expected = sess_mod.last_session(sessions, asof)
    r = regime_mod.assess(ref, cfg, asof)
    _log(r.banner())

    # Live only when `asof` is genuinely today in ET. A replay reads the settled bar for
    # `asof`, which carries the whole day's volume, so scaling the threshold by a
    # wall-clock time that has nothing to do with `asof` would be noise. Wall-clock `now`
    # was previously used unconditionally, which meant `--asof` did not make this command
    # reproducible at all despite the docstring's claim.
    live = asof == datetime.now(ET).date()
    now_et = datetime.now(ET).replace(tzinfo=None) if live else None

    override = _regime_override(args, r)
    if not r.longs_allowed and not override:
        _log("regime not GREEN — EP candidates suppressed (§1)")

    groups: dict[str, list] = {}
    if r.longs_allowed or override:
        groups["ep"] = _run_ep(
            provider, {}, cfg, asof, window="premarket", now_et=now_et,
            sessions=sessions, expected=expected, live=live,
        )
        _log(f"EP (prev-session after-close + this morning's before-open): "
             f"{len(groups['ep'])}{_OVERRIDE_LOG if override else ''}")

    _mark_regime_override(groups, r, override)
    stats = {
        "run_time_et": now_et.strftime("%H:%M") if now_et else "replay (settled bars)",
        "expected_session": str(expected),
        "prev_session": str(sess_mod.previous_session(sessions, asof)),
        "note": "volume thresholds time-scaled; pre-market volume still building"
        if live else "replay — gap/volume read from settled daily bars, not live pre-market",
    }
    if override:
        stats["regime_override"] = f"ON — long setups are research output, regime was {r.state}"
    flat = [c for v in groups.values() for c in v]
    run, label = _run_names(override, "premarket", "pre-market", limited=bool(args.limit))
    jpath = cand_mod.save(asof, run, r.as_dict(), flat, cfg, stats)
    text = report_mod.render(asof.isoformat(), label, r, groups, cfg, stats,
                             regime_override=override)
    rpath = _write_report(text, asof, run)
    _log(f"wrote {jpath}  and  {rpath}")
    if not args.quiet:
        print(text)
    return 0


def _run_ep(provider, bars, cfg, asof: date, window: str, now_et,
            sessions=None, expected=None, live: bool = False):
    """Shared EP path.

    Slow fields come from the overnight cache where possible — that split is what makes
    the morning run take seconds instead of fighting rate limits for 15 minutes.
    """
    sessions = sessions or []
    # Strictly before `asof`, NOT before the last settled session — the two differ by a
    # day exactly when it matters most. On a live 07:30 run `asof` is today and has not
    # traded, so the last settled session IS the previous session; measuring back from it
    # again would screen the wrong night's reporters. In replay `asof` has settled and the
    # two coincide. One expression covers both.
    prev = sess_mod.previous_session(sessions, asof)

    # Reach back a full week, not one day. The previous session is three days back on a
    # Monday and four after a long weekend, and the window filter now does the selecting —
    # so the fetch only has to be wide enough not to hide anything from it.
    events = provider.earnings_calendar(asof - timedelta(days=7), asof + timedelta(days=1))
    events = ep.earnings_universe(events, asof, window=window, prev_session=prev)
    if not events:
        return []

    cap = cfg["ep"]["max_candidates"]
    if len(events) > cap:
        # Truncation is a recall bug with no good ordering — there is no way to know which
        # name will gap before fetching its bars. Ordering by EPS surprise at least puts a
        # real §3.2 signal first instead of Yahoo's pagination order, which is what
        # silently dropped 222 of 342 names on 2026-08-04. Say so loudly.
        events = sorted(
            events,
            key=lambda e: (e.surprise_pct is not None, e.surprise_pct or 0.0),
            reverse=True,
        )
        _log(f"  ⚠ {len(events)} reporters exceeds ep.max_candidates={cap} — "
             f"dropping {len(events) - cap} lowest-surprise names. Raise the cap.")
        events = events[:cap]

    tickers = [e.ticker for e in events]
    _log(f"  earnings calendar ({window}): {len(tickers)} names"
         + (f" (prev session {prev})" if prev else ""))

    need_bars = [t for t in tickers if t not in bars]
    if need_bars:
        bars = {**bars, **_load_bars(provider, need_bars, asof, expected_end=expected)}

    from .data.base import Fundamentals

    slow = cache.read_slow(asof)
    # A slow-cache entry may be PARTIAL — `_market_caps` writes {"market_cap": ...} for the
    # whole universe. Mere presence is therefore not enough: without the `_full` marker an
    # EP name would be treated as cached and its float, short interest and institutional
    # ownership would all silently go unscored.
    missing = [t for t in tickers if not (slow.get(t) or {}).get("_full")]
    funds: dict[str, Fundamentals] = {}
    if missing:
        _log(f"  fetching slow fields for {len(missing)} names (cache miss)")
        funds = provider.fundamentals(missing)
        payload = {**slow}
        for t, f in funds.items():
            payload[t] = {**(payload.get(t) or {}), **vars(f), "_full": True}
        cache.write_slow(asof, payload)

    for t in tickers:
        if t in funds:
            continue
        raw = slow.get(t)
        if raw:
            fields = {
                k: v for k, v in raw.items()
                if k in Fundamentals.__annotations__ and k != "ticker"
            }
            funds[t] = Fundamentals(ticker=t, **fields)

    histories = {t: provider.earnings_history(t, limit=6) for t in tickers if t in bars}
    ev_map = {e.ticker: e for e in events}
    sub = {t: bars[t] for t in tickers if t in bars}

    quotes: dict[str, dict] = {}
    if window == "premarket":
        quotes, blind = _premarket_quotes(provider, sub, asof, live)
        # A name with neither a settled bar nor a pre-market print has NO knowable gap.
        # Leaving it in would hand `screen_one` its fallback, which reads `Open[-1]` — the
        # PREVIOUS session — and reports yesterday's gap as today's. Drop it and say so.
        for t in blind:
            sub.pop(t, None)
        if blind:
            _log(f"  ⚠ {len(blind)} names have no observable gap yet — excluded, not scored")

    def _oops(ticker: str, exc: Exception) -> None:
        _log(f"  ⚠ {ticker}: EP screen raised {type(exc).__name__}: {exc}")

    return ep.run(
        sub, funds, ev_map, histories, cfg, asof.isoformat(), now_et=now_et,
        quotes=quotes, require_gap=(window != "pending"),
        setup="ep_pending" if window == "pending" else "ep",
        on_error=_oops,
    )


def _premarket_quotes(provider, bars: dict, asof: date, live: bool):
    """Gap and volume for the morning window, from whichever source can actually see it.

    Two regimes, decided PER TICKER, and conflating them is the bug this exists to
    prevent:

    * The `asof` session has already settled (a replay, or a run after the close). Its
      daily bar holds the real open and the real volume — `screen_one`'s own default,
      which reads `Open[-1]/Close[-2]`, is then exactly right. Labelled `settled_bar` so
      nobody mistakes a replay for what was knowable at 07:30.
    * The `asof` session has NOT opened yet — the live 07:30 case. There is no bar, so the
      gap has to come from live pre-market prints. Without this the screen silently read
      the PREVIOUS session's bar and reported yesterday's gap as today's (TRAD-1).

    Deciding per ticker rather than per run matters: on a mixed set, one rule for
    everybody would give the other half a gap measured against the wrong session.

    Returns `(quotes, blind)` — the names in `blind` have no observable gap from either
    source and must not be screened at all.
    """
    settled = [t for t, df in bars.items() if _last_bar_date(df) == asof]
    pending = [t for t in bars if t not in settled]

    quotes = {t: {"basis": "settled_bar"} for t in settled}
    if settled:
        _log(f"  gap source: settled daily bar for {asof} ({len(settled)} names)")

    if not pending:
        return quotes, []

    if not live:
        _log(f"  ⚠ {len(pending)} names have no settled {asof} bar and this is not a live "
             "run — no pre-market data exists to fall back on")
        return quotes, pending

    _log(f"  gap source: live pre-market quotes for {len(pending)} names")
    sub = {t: bars[t] for t in pending}
    live_q = ep.quotes_from_premarket(sub, provider.premarket_quotes(pending))
    quotes.update(live_q)
    blind = [t for t in pending if t not in live_q]
    if blind:
        _log(f"  ⚠ {len(blind)} names had no pre-market print")
    return quotes, blind


def _last_bar_date(df) -> date | None:
    if df is None or df.empty:
        return None
    try:
        return pd.Timestamp(df.index[-1]).tz_localize(None).date()
    except (TypeError, AttributeError):
        return pd.Timestamp(df.index[-1]).date()


def _run_names(override: bool, run: str, label: str, limited: bool = False) -> tuple[str, str]:
    """Route a non-canonical run to its own files.

    Both writers key off `run`, so a research run would otherwise overwrite the day's real
    `<date>-eod.json` — the canonical artifact that `/screen` reads and that design rule 4
    calls the research asset. Replacing a full-universe gated run with an ungated one, or
    with a `--limit` test, corrupts the base rate silently and there is no second copy.
    Flagging the candidates is not enough; the file has to be a different file.

    `--limit` has always been named in this docstring but was never actually routed, so a
    truncated test run overwrote the day's full-universe artifact — which is exactly what
    happened to `2026-08-03-eod-research.json` while TRAD-1 was being implemented. A
    150-symbol run is not the same observation as a 5,651-symbol one and must not be
    allowed to impersonate it.
    """
    if limited:
        return f"{run}-limited", f"{label} — LIMITED UNIVERSE (test run)"
    return (f"{run}-research", f"{label} — RESEARCH") if override else (run, label)


def _regime_override(args, r) -> bool:
    """True when --ignore-regime is actually doing something.

    False when the regime is GREEN — there is nothing to override, and a run that would
    have produced identical output must not be labelled as if it took a risk.
    """
    return bool(getattr(args, "ignore_regime", False)) and not r.longs_allowed


def _mark_regime_override(groups: dict[str, list], r, override: bool) -> None:
    """Mark long candidates that only exist because the gate was overridden.

    Two distinct jobs. The flag warns whoever reads the report. The metric marks the JSON,
    so a later factor study (§8.3) can exclude these from a measured win rate — candidates
    the gate would have hidden are not candidates this system put forward, and letting them
    into the base rate would quietly corrupt the one number the log exists to produce.

    Only §1-gated setups are touched. Parabolics run in every regime, so marking them would
    be a lie about why they are on the page.
    """
    if not override:
        return
    for setup in GATED_SETUPS:
        for c in groups.get(setup) or []:
            c.metrics["regime_override"] = True
            c.metrics["regime_state_at_screen"] = r.state
            c.flags.append(
                f"⚠ RESEARCH ONLY — surfaced with --ignore-regime while the regime was "
                f"{r.state}. §1 says do not initiate longs here. Trading these anyway is the "
                "exact behaviour that cost Kullamagi ~$60M over nine months (§5.4)."
            )


def _annotate_caps(candidates, caps, cap_unknown, cfg) -> None:
    """Record the cap on every candidate, and flag the ones the floor could not be applied to."""
    floor = cfg["universe"].get("min_market_cap")
    for c in candidates:
        mc = caps.get(c.ticker)
        c.metrics.setdefault("market_cap", mc)
        if mc is not None:
            c.key_levels["market_cap_usd"] = round(mc)
        elif c.ticker in cap_unknown and floor:
            c.unscored.append("market_cap (unavailable — the cap floor could not be applied)")
            c.flags.append(
                f"⚠ Market cap unknown, so the ${floor / 1e6:.0f}M floor was NOT applied to "
                "this name. Verify size before trading — sub-$100M names carry dilution, "
                "borrow and halt hazards (§4.7, §8.4)"
            )


def _market_caps(provider, asof: date, tickers: list[str]) -> dict[str, float | None]:
    """Market caps, cached in the slow tier.

    Caps barely move day to day, so only genuinely new names cost a request. The first run
    on a full universe takes several minutes; later runs are effectively free. This is the
    same slow/fast split that makes the 7:30am EP pass viable.
    """
    slow = cache.read_slow(asof)
    caps = {t: (slow.get(t) or {}).get("market_cap") for t in tickers}
    missing = [t for t, v in caps.items() if v is None]
    if not missing:
        return caps

    _log(f"fetching market cap for {len(missing)} names (cache miss) — this is the slow step")
    fetched = provider.market_caps(missing)
    payload = {**slow}
    for t, mc in fetched.items():
        payload[t] = {**(payload.get(t) or {}), "market_cap": mc}
        caps[t] = mc
    cache.write_slow(asof, payload)
    return caps


def cmd_heat(args) -> int:
    from .heat import report as heat_report

    cfg = load_config(args.config)
    print(heat_report(cfg))
    return 0


def _add_common(parser, *, suppress: bool = False, screening: bool = False) -> None:
    """Shared flags.

    Subparsers use `default=SUPPRESS` so that an absent flag does not overwrite a value
    already parsed at the top level. Without it, `tradez --asof 2024-03-01 regime` silently
    DROPS the date and reports today — a quietly ignored --asof is exactly how a replay run
    produces wrong numbers while looking fine.

    `screening` adds the flags that only mean something to a command that runs screens.
    """
    d = argparse.SUPPRESS if suppress else None
    parser.add_argument("--config", default=d, help="path to screener.yml")
    parser.add_argument("--asof", type=lambda s: date.fromisoformat(s), default=d,
                        help="run as of this date (YYYY-MM-DD); makes runs replayable")
    parser.add_argument("--limit", type=int, default=d,
                        help="cap universe size — use for quick tests")
    parser.add_argument("--quiet", action="store_true", default=d,
                        help="write files without printing the report")
    if screening:
        parser.add_argument(
            "--refresh-bars", action="store_true", default=d,
            help="bypass the bar cache entirely. The escape hatch for a cache that is "
                 "already poisoned — a run normally refetches short names by itself.",
        )
        parser.add_argument(
            "--ignore-regime", action="store_true", default=d,
            help="RESEARCH ONLY: run breakouts and EPs even when the §1 gate says no new "
                 "longs. Output is flagged and marked regime_override in the JSON so it "
                 "can be excluded from win-rate measurement. Not a trading mode.",
        )


def main(argv=None) -> int:
    p = argparse.ArgumentParser(
        prog="tradez",
        description="Daily candidate screener for breakouts, episodic pivots and parabolics.",
    )
    # Shared flags are declared on BOTH the top-level parser and every subparser, so
    # `tradez eod --asof X` and `tradez --asof X eod` both work. The second form alone is
    # not what anyone types.
    _add_common(p, screening=True)
    sub = p.add_subparsers(dest="cmd", required=True)
    helps = {
        "eod": "5:30pm ET batch — breakouts, parabolics, after-close EPs (script only)",
        "premarket": "7:30am ET pass — adds before-open earnings reporters",
        "regime": "print the market regime gate (§1) and exit",
        "heat": "portfolio heat from config/positions.yml (§8.1)",
    }
    for name, fn in (("eod", cmd_eod), ("premarket", cmd_premarket),
                     ("regime", cmd_regime), ("heat", cmd_heat)):
        sp = sub.add_parser(name, help=helps[name], description=helps[name])
        _add_common(sp, suppress=True, screening=name in ("eod", "premarket"))
        sp.set_defaults(func=fn)

    args = p.parse_args(argv)
    for k, v in (("config", None), ("asof", None), ("limit", None), ("quiet", False),
                 ("ignore_regime", False), ("refresh_bars", False)):
        if not hasattr(args, k):
            setattr(args, k, v)
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
