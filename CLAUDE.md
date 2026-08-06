# tradez

Daily candidate screener for the three Kullamägi/Stockbee setups: **breakouts**,
**episodic pivots**, **parabolic shorts/longs**.

`README.md` covers setup, commands and the daily workflow — point users there rather than
re-explaining how to run things. `docs/cache.md` and `docs/scoring.md` cover the two
mechanisms that are easy to get wrong from reading the code alone: cache staleness per tier,
and the hard/soft criteria split behind every score.

**`LEARNINGS.md` at the repo root is the spec.** Every `§x.y` reference in code, config,
commands and commit messages points there. Read the relevant section before changing a
screen — the thresholds are not arbitrary and several of them were calibrated against the
annotated chart examples rather than copied from the text.

## What this system is

**A shortlisting tool, not a trade-management tool.** It surfaces sound candidates and
explains why. It does not time entries, does not emit stop or target prices, and has no
notion of order placement. Entry timing is the trader's decision, made live.

## The hard boundary: scripts vs agent

| Scripts do | The agent does |
|---|---|
| All arithmetic | Read earnings releases and news |
| All filtering and ranking | Judge whether a catalyst is genuinely game-changing |
| Sizing (`sizing.py`) | Compare guidance against consensus |
| The regime gate | Count analyst price-target raises |
| Everything replayable | Detect sector-theme membership |

**Never let the model do any of the left column.** Specifically:

- Never recompute a number the screener produced. If it looks wrong, say so.
- Never filter numerically or reject a candidate. Score and rank. The expensive error is
  missing the one trade in thirty that carries 90% of the profit — not reading an extra
  dossier.
- Never size a position, set a stop, or place an order.
- Never add a price target or stop price to a report. They are omitted deliberately:
  stops are intraday-determined (low of entry day for longs, high of day for shorts) and
  are genuinely unknowable the night before.

Agent output goes in the candidate's `agent` block, structurally separate from `why`, so
machine-derived and model-derived reasoning can never be confused when reviewing a loss.

## Design rules

1. **Screens emit features and scores, never verdicts.** Every disputed threshold from §9
   lives in `config/screener.yml` as data, never as an `if` in code.
2. **Favour recall.** Gates are loose floors; quality goes into the score. A false positive
   costs ninety seconds of reading; a false negative costs the tail that pays for
   everything.
3. **Pure functions of `(bars, asof)`.** No screen does I/O. That is what keeps the replay
   harness a thin wrapper rather than a refactor.
4. **Retain metrics for every candidate**, including low scorers and names never traded.
   `data/candidates/*.json` is the research asset — it is what later yields factor lift
   and your own measured win rate (§8.3).
5. **Report what you could not evaluate.** A missing field is "unscored", never a failed
   test. Free data cannot see fund count at all.

## Commands

```bash
uv run tradez eod          # 5:30pm ET batch — script only, unattended cron
uv run tradez premarket    # 7:30am ET pass
uv run tradez regime       # just the master switch
uv run tradez heat         # portfolio heat (§8.1)

uv run pytest              # 125 offline tests
uv run pytest -m archive   # 19 network tests against the LEARNINGS.md chart examples
```

Slash commands: `/screen`, `/ep-dossier`, `/heat`, `/journal`. Skill: `ep-research`.

## Schedule

Canonical in **ET**. Cron must set `TZ=America/New_York` so US daylight-saving is handled
automatically instead of silently shifting both runs by an hour twice a year.

| Run | ET | WIB (local) | Attended |
|---|---|---|---|
| EOD batch | 5:30pm | 04:30 next day | No — cron |
| Morning review | any | ~07:00–10:00 | Yes, `/ep-dossier` |
| Pre-market | 7:30am | 18:30 | Yes |

Two of the three setups need no pre-market data at all — breakout consolidations and
parabolic day-counts come off settled daily bars. So the breakouts and parabolics in each
morning's report already exist from the night before, and can be read at leisure.

**EPs are the exception, and the distinction is the one this system got wrong for two
days.** An after-close catalyst is *known* the previous evening, but it has not *gapped*
yet — and the gap is a hard criterion. Known and measurable are not the same thing:

| Run | EP window | Why |
|---|---|---|
| `eod` | reporters going into tonight's close | Dossier queue. Gap and volume are **unscored**, not failed. Ranked on what is knowable tonight: neglect, cap, float, short interest, institutional ownership |
| `premarket` | **previous session's after-close reporters** + this morning's before-open reporters | The first and only moment the gap exists and the trade is still available |

The pre-market run owns the gap. It reads it from live pre-market prints, or from the
settled daily bar when replaying a past date — labelled `basis` either way, because a
replay sees a full session's volume that a live 07:30 run could not have.

Screening only before-open names in the morning is what missed PLTR: reported AMC
2026-08-03, gapped +15.5% into a +29% day on 2026-08-04, absent from that morning's list
(TRAD-1).

## Known limitations (free data)

| Limitation | Consequence |
|---|---|
| No delisted tickers | Replay is survivorship-biased and **optimistic** (§8.5). The concrete trigger to buy a paid feed |
| No fund count | A §3.2 explosiveness factor is unscorable; reported as unscored |
| Short interest published twice monthly | Days-to-cover up to 2 weeks stale — a soft prior, never a gate |
| No same-day PT-raise counts | The agent fetches these from news |
| **No live pre-market volume** | Prices stream in real time; every 1-minute bar reports `Volume: 0` until the session closes, and no `preMarketVolume` field exists. So a live 07:30 run reports `volume_mult` as **unscored** and gates on the gap alone — §3.1's ~10x ADV, the strongest single confirmation, has to be checked on your broker. Never let this become a hard gate: it would empty the live screen while looking like an ordinary quiet morning |
| Ticker history rewritten on SPAC mergers | e.g. $LAZR has no pre-2021 data (was Gores Metropoulos) |

Swapping providers means writing one class against the `MarketDataProvider` protocol in
`src/tradez/data/base.py` — no screen changes.

## Traps that have already bitten

- **Lookahead via the cache.** The bar cache merges fetches, so a frame cached to today
  extends past an earlier `--asof`. The provider clips to the requested window; do not
  remove `_clip`. A regression test covers it.
- **Cache coverage.** Cache hits require a recorded date range that actually spans the
  request, and writes merge rather than overwrite. Both were bugs; both are tested.
- **Coverage must record what ARRIVED, not what was asked for.** Recording the request
  unconditionally let a throttled fetch be filed as full coverage; `bars_fresh` then
  returned a hit for twelve hours and every screen scored stale bars under today's date.
  5,199 of 5,651 tickers were in that state and the only visible tell was `regime.asof`
  in the JSON. `record_coverage` now trusts the request only when the fetch reached the
  last real session, and every run aborts rather than screening a universe whose bars
  cannot reach it (TRAD-1).
- **The session calendar comes from the index frame, uncached.** `asof - 1 day` is wrong
  every Monday and after every holiday. `sessions.py` reads the real sessions off SPY's
  own bars — and that fetch must bypass the cache, or the calendar inherits exactly the
  staleness it exists to detect.
- **`filter_most_active=True`** is yfinance's default on the earnings calendar and would
  exclude exactly the neglected low-volume names §3.2 wants. Always pass `False`.
- **`auto_adjust=True`** is not optional. Unadjusted bars manufacture phantom gaps at
  every split and would fire both the EP and parabolic screens on them (§8.5).
- **Consolidation search.** Searching for the *tightest* window is degenerate — shorter
  windows always have smaller ranges, so it returns `min_days` every time. It finds the
  longest window within a range bound, stopping at a sharp expansion so the base does not
  swallow the preceding impulse.

## Calibration note

§3.1 states a 10% gap and ~10x volume for an EP. Bonde's own ENPH case study
(2022-07-27) gapped **+8.9% on ~4x ADV** and then ran $216→$340. Gating at the stated
numbers rejects the canonical example, so those became *scoring* criteria and the gates
are looser floors. **Prefer evidence from the archived examples over numbers quoted in the
text**, and record the reasoning in `screener.yml` when you do.
