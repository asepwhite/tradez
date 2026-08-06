# tradez

Daily candidate screener for three trade setups — **breakouts**, **episodic pivots (EP)**,
and **parabolic shorts/longs** — synthesised from Kristjan Kullamägi's writing and
interview and Pradeep Bonde's (Stockbee) EP videos.

It surfaces sound candidates and explains *why* each one was picked. It does not time
entries, does not emit stop or target prices, and never places orders.

**Three documents, three jobs:**

| File | What it is |
|---|---|
| `README.md` | ← you are here. How to run it |
| `LEARNINGS.md` | **The spec.** The methodology itself. Every `§x.y` in code and output points here |
| `CLAUDE.md` | Instructions for Claude Code — the script/agent boundary and design rules |

Plus `docs/`, for the two mechanisms whose behaviour is not obvious from either:

| File | What it is |
|---|---|
| [`docs/cache.md`](docs/cache.md) | What `data/cache/` holds, when each tier goes stale, how to invalidate it |
| [`docs/scoring.md`](docs/scoring.md) | Hard vs soft criteria, the weights per setup, how ranking works and what the score is not |

---

## Setup

Requires macOS or Linux. Python is managed by `uv`, so you don't need one installed.

```bash
brew install uv                 # or: curl -LsSf https://astral.sh/uv/install.sh | sh
cd /Users/akbars/Code/tradez
uv sync                         # creates .venv, installs deps, pins Python 3.13
```

Verify:

```bash
uv run tradez --help
uv run pytest                   # 125 offline tests, ~1s
```

That's the whole install. Data comes from yfinance (free, no API key).

---

## Quick start

```bash
uv run tradez regime            # is the market even tradeable? (~5s)
uv run tradez eod               # the full nightly batch (~2 min)
```

`eod` prints a report and writes two files. Start with `regime` — if it isn't GREEN, long
setups are suppressed and there is much less to read.

To try it fast without scanning all 5,651 symbols:

```bash
uv run tradez eod --limit 300   # ~10s
```

---

## Commands

```bash
uv run tradez eod         # 5:30pm ET batch: breakouts, parabolics, after-close EPs
uv run tradez premarket   # 7:30am ET pass: adds before-open earnings reporters
uv run tradez regime      # just the master switch (§1)
uv run tradez heat        # portfolio heat from config/positions.yml (§8.1)
```

Flags work before or after the subcommand:

| Flag | Effect |
|---|---|
| `--asof YYYY-MM-DD` | Run as of a past date. Every screen is a pure function of `(universe, asof)`, so runs are replayable |
| `--limit N` | Cap the universe. For quick tests |
| `--quiet` | Write files without printing the report |
| `--config PATH` | Use a different `screener.yml` |
| `--ignore-regime` | **Research only.** Run breakouts and EPs even when §1 says no new longs. `eod` and `premarket` only — see below |

### `--ignore-regime`

When the regime is not GREEN, `eod` and `premarket` skip the breakout and EP screens
entirely — they do not run and return nothing, they never run. This flag runs them anyway,
so you can see what the gate hid.

It is a research tool, not a trading mode, and the output says so in three places:

- The report opens with a **REGIME OVERRIDE** banner, and each gated section is headed
  `⚠️ RESEARCH ONLY`.
- Every breakout and EP candidate carries a flag and `metrics.regime_override: true` in the
  JSON, so these can be excluded when measuring your own win rate (§8.3).
- Output goes to **separate files** — `<date>-eod-research.json` and `.md`. A research run
  never overwrites the day's real artifact.

Parabolics are untouched by all of this: §1 makes them regime-agnostic, so they run in
every regime and are never marked.

```bash
uv run tradez eod --ignore-regime     # writes data/reports/<date>-eod-research.md
```

Timings measured on a full run: **~2 minutes** cold for all 5,651 symbols (5,651 → 2,752
after liquidity filters). A warm cache cuts repeat runs to seconds.

### From Claude Code

| Command | Does |
|---|---|
| `/screen` | Runs the screener, presents the report, appends portfolio heat |
| `/ep-dossier TICKER` | Researches an EP's catalyst — the part scripts can't do |
| `/heat` | Portfolio heat with interpretation |
| `/journal TICKER ...` | Logs a trade with 1R fixed at entry |

---

## Output

Each run writes:

```
data/reports/2026-07-24-eod.md        readable report
data/candidates/2026-07-24-eod.json   every candidate + every metric  ← the research asset
```

`data/candidates/` is committed to git on purpose. It retains metrics for *every*
candidate, including low scorers and names you never trade, which is what later lets you
compute your own win rate and factor lift (§8.3). `data/reports/` is git-ignored — it can
always be re-rendered from the JSON.

A candidate looks like this:

```
### XPOF — score 8.0/10

**Why:**
- Gap up: +10.6% (gate +7.0%)
- Volume vs ADV: 12.55x (gate 3.00x)
- Gap at the §3.1 ideal: +10.6% (gate +10.0%)
- Neglect (6-mo return): -32.6% (gate +30.0%)
- Market cap: $310M — explosive (<$2B)
- Float: 26,161,399 (gate 50,000,000)
- Short interest: 14.1d (gate 5.0d)
- Quiet before the catalyst: $8M

**Key levels:**
close 14.05 · 10-day 10.22 · 20-day 10.52 · ADR 7.23% · earnings AMC
```

**Every `why` line carries the number that fired it.** That is the point — when a trade
fails you can see exactly what the screener thought it saw. `<details>` blocks hold the
criteria that *didn't* fire, so nothing is hidden.

### Reading it

1. **Regime first.** GREEN = breakouts and EPs live. AMBER = no new longs, come off margin.
   RED = no long candidates emitted at all. Parabolic shorts run regardless — they're
   regime-agnostic (§1).
2. **Score ranks, it does not qualify.** Everything listed passed the structural gates.
   Score is the weighted soft criteria. Read the `why` lines, not just the number.
3. **Zero candidates is the normal outcome.** Bonde had *two* qualifying EPs in an entire
   earnings season (§3.4). A screen producing five a day is mis-tuned.
4. **Check `⚠ Unscored`.** Free data can't see fund count at all, and short interest is up
   to two weeks stale.

---

## Daily workflow (WIB / UTC+7)

The US session runs 20:30–03:00 your time, which works out conveniently:

| Local | ET | What |
|---|---|---|
| 04:30 | 5:30pm prev | `eod` runs by itself via cron. You're asleep |
| **07:00–10:00** | 20:00–23:00 prev | **Read the report.** Most of the day's candidates are already here — breakouts and parabolics come off settled daily bars, and after-close earnings were known last night. Run `/ep-dossier` on anything interesting. Hours available |
| **18:30** | **7:30am** | `premarket` — adds before-open earnings reporters, refreshes gaps |
| 20:30 | 9:30am | Open. You decide entries |

The morning window is the unhurried one and covers the bulk. The 7:30am ET run only *adds*
before-open reporters.

---

## Scheduling

```bash
bash scripts/install_cron.sh
```

Installs the 5:30pm ET `eod` job (04:30 your time). The `premarket` entry is commented out
by default since it's an interactive step you drive with `/screen premarket`.

**`TZ=America/New_York` is set in the crontab and must stay.** Times are defined in market
time; without it, US daylight-saving silently shifts the run by an hour twice a year.

If `data/logs/eod.log` stays empty, macOS may need to grant `/usr/sbin/cron` Full Disk
Access under System Settings → Privacy & Security.

---

## Configuration

Everything tunable lives in **`config/screener.yml`** — no thresholds are hardcoded.

Start here:

```yaml
account:
  size_usd: 100000        # only used for the share estimate
  risk_pct: 0.005         # 1R. §5.1 — ≤0.5% typical, 1% max
```

`config/positions.yml` is hand-maintained and feeds `tradez heat`:

```yaml
positions:
  - ticker: ASPN
    setup: breakout
    shares: 428
    entry: 17.61
    stop: 17.61          # your CURRENT stop — initial, breakeven, or trailing
    last: 24.90
    theme: aerogel       # tag correlated names — five in one theme is ONE trade (§8.1)
```

That yields:

```
- Entry heat (positions below breakeven):     $713 (0.71%)  — suggested cap 3-5%
- Give-back heat (unrealised profit exposed): $3,120 (3.12%) — suggested cap 15-20%
```

**Give-back heat is the number worth watching.** In the example above ASPN has $3,120
exposed against an original 1R of $500 — 6.2x — while entry heat reads $0. The R framework
measures risk at entry and then stops measuring; this is the exposure that grows silently
*because you are winning*, and it is the mechanism of the Nov 2021 drawdown described in
§8.1. Neither source tracks it.

**Before editing any threshold, read the relevant `LEARNINGS.md` section.** Several were
calibrated against the annotated chart examples rather than copied from the text — see the
note at the bottom of this file.

---

## Tests

```bash
uv run pytest               # 125 offline tests, no network, ~1s
uv run pytest -m archive    # 16 network tests against the real chart examples
```

The archive suite is the one that matters. It replays the screens against the annotated
examples in `LEARNINGS.md` — $ENPH 2022-07-27, $TSLA June 2020, $LAES December 2024, $AIG
March 2009, $SMCI January 2024 and others. A screen that can't find $ENPH on its EP day is
wrong no matter how reasonable the code looks. Run it after touching any screen.

---

## Troubleshooting

**`possibly delisted; no price data found`** — normal. The symbol directory includes names
Yahoo has no history for. They're skipped.

**`Quote not found for symbol`** — same, on the fundamentals path.

**Zero EP candidates** — usually correct (see above). Confirm with
`uv run tradez regime`; if not GREEN, EPs are suppressed by design.

**Zero breakout candidates** — check the regime first. If it is AMBER or RED the screen was
never run, which is not the same as it finding nothing; the report says so at the top. To
see what was suppressed, `uv run tradez eod --ignore-regime` (research only).

**A stale or wrong-looking run** — clear the cache:
```bash
rm -rf data/cache/bars data/cache/bars_meta.json
```
Delete both together. For the fundamentals and symbol-directory tiers — neither of which
ever expires on its own — see [`docs/cache.md`](docs/cache.md).

**Rate limiting / hangs** — yfinance is unofficial and occasionally throttles. Re-run; the
cache means you only refetch what's missing.

---

## What it deliberately does not do

- **No stop prices.** Stops are intraday-determined — low of the entry day for longs, high
  of day for shorts (§2.3, §4.3) — and genuinely unknowable the night before. What you get
  instead is ADR: the width beyond which §2.3 says *skip the trade*, never widen the stop.
- **No profit targets.** The exit is one rule for every long, stated once in the report
  footer rather than repeated per ticker: partial 1/3–1/2 into strength on days 3–5, stop to
  breakeven, then exit on the first **close** below the 10- or 20-day MA (§2.4).
- **No entry timing.** Yours to call.
- **No order placement.** No broker integration exists.

## Known limitations (free data)

| Limitation | Consequence |
|---|---|
| No delisted tickers | Historical replay is survivorship-biased and **optimistic** (§8.5). This is the concrete trigger to buy a paid feed |
| No fund count | A §3.2 explosiveness factor is unscorable — reported as unscored, never as a miss |
| Short interest published twice monthly | Days-to-cover up to 2 weeks stale. A soft prior, never a gate |
| Ticker history rewritten on SPAC mergers | e.g. `$LAZR` has no pre-2021 data (it was Gores Metropoulos) |
| Borrow cost/availability, halts, SSR | Invisible. Every parabolic short carries these as explicit flags |

Swapping to a paid provider means writing one class against the `MarketDataProvider`
protocol in `src/tradez/data/base.py`. No screen changes.

## A calibration note worth knowing

`LEARNINGS.md` §3.1 states an EP needs a 10% gap on ~10x volume. Bonde's own ENPH case
study gapped **+8.9% on ~4x ADV** — and then ran $216→$340.

Gating at the stated numbers rejects the canonical example. So those became *scoring*
criteria and the gates are looser floors, with the reasoning recorded in `screener.yml` and
a test that fails if anyone tightens them back past the evidence.

The general rule when you tune this: **prefer evidence from the archived examples over
numbers quoted in the text.**
