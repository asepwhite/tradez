# Learnings: The Three Kullamägi / Stockbee Setups

Distilled from three sources in `materials/`:

| Tag | Source | What it is |
|---|---|---|
| **[Q-BLOG]** | `qullamagie/3 TIMELESS setups…html` (Jan 2021, upd. Apr 2021) | Kullamägi's own written rulebook + 23 annotated charts |
| **[Q-BOOK]** | `qullamagie/kristjan-kullamagi-chapter.md` (Schwager & Coyle, *Market Wizards: The Next Generation*, ch. 1, interview ~2025) | Same three setups, 4 years later, plus the story of the $105M → $45M blow-down |
| **[SB]** | `stockbee/Episodic-Pivots-Transcripts.md` (Pradeep Bonde / Stockbee, 5 videos) | The EP setup from the man who invented it — much deeper on selection and entry |

Attribution matters here because the sources **disagree on specifics** (stop width, consolidation
length, entry timing). Those disagreements are called out in [§9](#9-where-the-sources-disagree)
rather than averaged away. Anything that is my own arithmetic or inference is labelled
**[INFERRED]**.

Lineage worth knowing: Kullamägi invented none of this. EP and the "momentum burst" breakout both
come from Bonde/Stockbee; the parabolic short came from traders on social media; Bonde in turn
traces EP to Paul Tudor Jones via the earlier *Market Wizards* books. Kullamägi's contribution was
verifying each pattern across thousands of historical charts and building the risk discipline around
them. `[Q-BOOK]`: *"I haven't invented anything."*

---

## 0. The 60-second version

| | **Breakout** (momentum burst) | **Episodic Pivot** (EP) | **Parabolic Short** |
|---|---|---|---|
| **Trigger** | Technical: consolidation after a big move | Fundamental: news/earnings surprise | Technical: exhaustion after a vertical move |
| **Direction** | Long | Long (short variant exists) | Short (long variant exists) |
| **Frequency** | Many per week in a bull market | A handful per earnings season that truly qualify | A few clusters per year |
| **Hold** | 3–5 days to several months | Weeks to months | 2–10 days |
| **Win rate** | "Well below 50%" `[Q-BOOK]` | Not stated in any source | Higher if you wait for A+ `[Q-BLOG]` |
| **Payoff** | 10–20x risk common in bull mkt `[Q-BLOG]` | The biggest: 50%–800% moves `[SB]` | 5–10x risk `[Q-BLOG]` |
| **Needs bull market?** | **Yes, critically** | **Yes, critically** | **No** |
| **Worst-case risk** | Overnight gap | Overnight gap + wide stop | **Unbounded** (squeeze + halts) |

Everything below hangs off one structural idea that all three share:

> **Enter into strength at a point where the "wrong" answer is immediately obvious and cheap.**
> Every entry is at an opening-range extreme, so the same bar that triggers you also defines your
> stop a few percent away. That is the entire source of the 5–20x reward/risk. You are not paid for
> being right often — you are paid for being wrong *cheaply*.

---

## Primer: R, the unit everything is measured in

Every risk and return figure in this document is denominated in **R**. This section is unnumbered on
purpose so the `§` cross-references elsewhere stay stable — but read it before §5 (sizing) or §8
(gaps), both of which assume it.

### What R is

**R is one unit of risk: the dollars you lose if your stop is hit.** It is fixed at the moment you
enter and never changes for that trade. Every outcome is then expressed as a multiple of it. `+4R` is
a gain of four times what you risked; `−1R` is the stop hitting exactly as planned.

The term comes from Van Tharp's work. The mechanics below are all you need.

### The identity that makes it click

```
R-multiple of an outcome  =  (% the stock moved)  ÷  (% your stop was away)
```

A stock that moves 20% while your stop sat 5% away is a **4R** win. The *same* 20% move with a 10%
stop is only **2R**.

R has nothing to do with how far the stock travelled. It is how far it travelled **relative to what
you were risking**. Two traders can catch an identical move and one earns 4R while the other earns
1.3R.

### A worked trade

Account $100,000, risk budget 0.5% per trade → **1R = $500.** Breakout triggers at $50.00, low of day
$47.50.

```
Risk per share  = $50.00 − $47.50   = $2.50
Shares          = $500 ÷ $2.50      = 200
Position value  = 200 × $50          = $10,000   (10% of account ✓ under the 20% cap)
Stop distance   = $2.50 ÷ $50        = 5%        (so this trade requires ADR ≥ 5%)
```

| Exit | Stock move | P&L | R | % of account |
|---|---|---|---|---|
| $47.50 (stop) | −5% | −$500 | **−1R** | −0.5% |
| $52.50 | +5% | +$500 | **+1R** | +0.5% |
| $60.00 | +20% | +$2,000 | **+4R** | +2.0% |
| $75.00 | +50% | +$5,000 | **+10R** | +5.0% |
| $100.00 | +100% | +$10,000 | **+20R** | +10.0% |

The last column gives the conversion you need constantly:

> **R-multiple × risk % = account %.** +4R at 0.5% risk is +2% of the account.

### Why R rather than dollars or percent

- **Comparability.** A $3 biotech and a $400 megacap, both risked at 0.5%, are both 1R — so `+4R`
  means the same thing in both and you can average across them. Dollars stop working as the account
  grows; stock-percentages stop working across different volatilities.
- **It separates the decision from the sizing.** Logging R tells you whether your *setup selection*
  is good independently of whether you *sized* it well. Two different skills, two different fixes.

### Real trades are blended

The exit rule (§2.4) sells 1/3–1/2 into strength at days 3–5 and trails the rest, so a trade has two
exits at two R-multiples and you report the sum. Same trade as above — 200 shares, 1R = $500:

**Scenario A — it works:**
```
Day 4:   sell 100 @ $58   →  100 × $8  = $800     = +1.6R
         move stop on the remaining 100 to breakeven ($50)
Week 6:  closes below the 10-day, exit 100 @ $72
                          →  100 × $22 = $2,200   = +4.4R
                                          TOTAL     +6.0R
```
Risk stayed capped at $500 throughout. Once the stop moved to breakeven, the *worst* remaining
outcome became +1.6R.

**Scenario B — the common winner:** partial at $58 (+1.6R), then it reverses and the remainder stops
at breakeven (0R). **Total +1.6R.** A win, but a small one — and the most frequent kind.

**Scenario C:** fails on day one, stop hits. **−1R.**

So the distribution is not "wins and losses." It is: many −1R, a thick cluster of +0.5R to +2R, and
rarely something enormous.

### Expectancy, and why the tail is everything

```
Expectancy = (win rate × avg win in R) − (loss rate × avg loss in R)
```

The figures used in §5.3 — 30% win rate, +4R average win, −1R average loss — give
`(0.30 × 4) − (0.70 × 1) = +0.5R per trade`. But "+4R average win" hides the shape. A concrete
30-trade run producing exactly those statistics:

| Outcome | Count | R each | Total |
|---|---|---|---|
| Stopped out | 21 | −1R | −21R |
| Partial taken, rest at breakeven | 5 | +1.5R | +7.5R |
| Solid runner | 3 | +5R | +15R |
| **The one that ran** | **1** | **+14.5R** | **+14.5R** |
| | **30** | | **net +16R** |

Win rate 9/30 = 30% ✓ · average win 37R ÷ 9 = 4.1R ✓ · +16R ÷ 30 = +0.53R per trade ✓
At 0.5% risk, +16R = **+8% of account over 30 trades**; ~200 trades/year → ~+53% before compounding.

**Now delete the single best trade.** Net falls from +16R to **+1.5R over 30 trades** — breakeven
after commissions. One trade in thirty carried 90% of the profit.

That is the structural signature of this style, and it drives three conclusions:

1. **Cutting a winner short is worse than taking a loss.** A stop-out costs 1R. Exiting a 15R runner
   at 2R costs 13R — thirteen stop-outs' worth.
2. **The LAES episode (§3.8) was the expensive version of this.** Sold on the EP day because it
   *closed a bit weak*, never hit the stop, then went +800% in under two weeks. Probably a −20R to
   −40R *decision* that appears in the log as a small win.
3. **The trailing-MA exit rule matters more than the entry rule.** The entry buys you a ticket into
   the distribution; the exit rule is what permits the tail to happen.

### Why the ADR rule is an R rule

§2.3 requires the stop to be no wider than ADR, and to **skip the trade** — never tighten the stop —
if the low of day is further away than that. Here is why that is an expectancy rule, not a safety
rule. Same $50 stock, same 20% move to $60, dollar risk held at $500 throughout:

| Stop distance | Risk/share | Shares | Position | Profit | **R** |
|---|---|---|---|---|---|
| 3% | $1.50 | 333 | $16,650 | $3,330 | **+6.7R** |
| 5% | $2.50 | 200 | $10,000 | $2,000 | **+4.0R** |
| 10% | $5.00 | 100 | $5,000 | $1,000 | **+2.0R** |
| 15% | $7.50 | 67 | $3,350 | $670 | **+1.3R** |

Identical idea, identical dollar risk, identical stock move — **5x difference in return**, purely from
where the stop sat. A wide stop quietly destroys expectancy while feeling safer.

But the naive conclusion — "always use the tightest stop" — is wrong. A stop tighter than the stock's
normal daily noise is hit at random, and the win rate collapses faster than the R-multiples grow. The
rule resolves this correctly by splitting the two jobs:

- **The low of the day sets *where* the stop goes** — a structurally meaningful level, not a
  percentage.
- **ADR sets *whether the trade is allowed*.** If the LOD is more than one average day's range below
  entry, the opening range is abnormally wide — a climactic or sloppy day — and the risk/reward is
  skewed. That is information about the setup, so you skip it.

The stop is never adjusted to fit the budget. The trade is either eligible or it is not.

### Four ways people corrupt their R log

1. **Widening the stop after entry.** This retroactively changes R and makes every number in the log
   meaningless. This is exactly the §3.5 hazard: enter believing 1R = $500 at a 5% stop, widen to
   10%, and 1R is silently $1,000 — you took a −2R loss and will record it as −1R.
2. **Confusing R with the stock's move.** "It went up 20%" tells you nothing until divided by stop
   distance.
3. **Thinking a breakeven stop changes R.** It does not. R is set at entry and remains the
   denominator forever. What changes is the worst-case *outcome*, from −1R to 0R.
4. **Logging intended rather than actual risk.** When the position-size cap binds before the risk
   budget does (§5.2), real risk is *below* 0.5% and that trade's 1R is smaller. Log what you
   actually risked or your R-multiples come out overstated.

### The habit

For every trade, write down entry, stop, shares and **`1R = $___` before sending the order.** Record
the outcome as a multiple of that number. After 50–100 trades you have your own win rate and average
win in R — which is what turns "25–30% is enough" from someone else's claim into something verified
about yourself (§8.3).

---

## 1. The master switch: market regime

This section comes first because ignoring it is the single most expensive mistake in either source.
Kullamägi lost ~$60M — over half his account — from Nov 2021 to mid-2022 doing exactly that.
`[Q-BOOK]`: *"If I had just followed my 10/20-day moving average rule, I would have avoided 90% of
my losses."*

**The rule** `[Q-BOOK]`:
- Apply the **10-day and 20-day SMA to the index** (not the stock).
- Both rising → uptrend → breakouts and EPs are live.
- **10-day crosses below the 20-day → caution.** Stop initiating longs, size down, come off margin.
- Self-assessed accuracy: *"keeps me out of the bad markets 80% of the time and in the good markets
  80% of the time."* Not a perfect filter — a sufficient one.

**Why it dominates**: *"Four out of five stocks move with the market… If you buy episodic pivots or
breakouts in a downtrending market, you will be stopped repeatedly, and it will destroy your
account."* `[Q-BOOK]`

**Asymmetry to internalise**: the filter gates **breakouts and EPs only**. The parabolic short is
regime-agnostic — *"it doesn't matter what kind of market you are in; you just focus on the stock."*
`[Q-BOOK]` This is why the three setups together are more robust than any one of them: the bear
market has a setup too.

**Secondary regime input**: Bonde and others use market **breadth** models (counts of stocks up/down
X% over N days, new highs vs new lows). Kullamägi ignores day-to-day breadth but *"will take notice
of extremes in breadth, which may only occur a few times per year."* `[Q-BOOK]`

---

## 2. Setup 1 — Breakout (a.k.a. Momentum Burst)

### 2.1 Definition

Leading stocks trend in **stair-steps**: a 20–50%+ impulse move, then a sideways pause on
contracting range and volume, then another impulse. The breakout trade buys the start of the *next*
impulse out of the pause. `[Q-BLOG]`, `[Q-BOOK]`

Bonde's underlying research finding: *"when stocks make explosive moves, most of the move is over in
three to five days."* `[Q-BOOK]` That is where the 3–5 day partial-profit rule comes from — it isn't
arbitrary.

**Three required components** `[Q-BLOG]`:
1. **A big prior move** — 30–100%+ sometime in the last 1–3 months, lasting a few days to a few weeks.
2. **An orderly pullback and consolidation** — higher lows, *tightening* range, ideally lower volume.
   Price "surfs" the rising 10- and 20-day MA, sometimes the 50-day.
3. **A range expansion** out of that consolidation.

**Universe filter — this is not optional.** Scan for the **top 1–2% of gainers over 1-month,
3-month, and 6-month** windows. That is how you isolate what is leading *right now*. `[Q-BLOG]`,
`[Q-BOOK]` The pattern alone is worthless: *"you want to focus on leading stocks… You improve the
odds by focusing on leading stocks, which is one of the conditions for the trade."* `[Q-BOOK]`

**Pattern aliases** `[Q-BLOG]`: flat channel, symmetrical triangle, descending triangle, high tight
flag (daily), "Holy Grail" (intraday). Same premise, different labels. Works on weekly, daily, and
1/5-min timeframes.

**Chart evidence in the blog** — three examples, 5–10 years apart, each shown before/after:
- **$TSLA 2020**: Feb spike to ~$195 → COVID flush to ~$70 → rising-wedge consolidation ~$145–170
  (trendlines drawn on the chart) → breaks out and runs to ~$360 by July.
- **$MNKD 2013**: $8 → $22 run → tight sideways pause on the 20-day → continues to ~$43 by August.
- **$AAXN/$TASR 2004**: $1 → $7.80 → small descending triangle at ~$6.50–7.50 near the 20-day →
  breaks to ~$32.

### 2.2 Entry

- Have the watchlist built **before the open**, with alerts set and share size already calculated.
  `[Q-BLOG]`
- Buy the **opening range high (ORH)**: the high of the first 1-min, 5-min, 30-min, or 60-min bar.
  (On the 60-min timeframe the first US bar is only 30 minutes, 9:30–10:00.) `[Q-BLOG]`
- **The timeframe choice is an explicit tradeoff** `[Q-BOOK]`: *"The longer the time range used for
  the entry signal, the worse the entry price, but the lower the risk of entering on a false
  breakout."* Short timeframe = better price, more false starts. Pick by experience level and by how
  clean the setup is.
- You can skip intraday charts entirely and just buy off the daily as it starts expanding. `[Q-BLOG]`
- **Anticipating** the breakout (buying inside the consolidation before it triggers) is possible but
  *"I don't find it as effective and more skill and experience is needed."* `[Q-BLOG]`

### 2.3 Stop / cut-loss

- **Stop = low of the day.** Always. `[Q-BLOG]`, `[Q-BOOK]`
- **Hard constraint**: the stop must be **no wider than the stock's ATR/ADR (ADTR)**. If ADR is 5%,
  the stop cannot be 5%+ away. If ATR is $0.50, the stop cannot be $0.50+ away. `[Q-BLOG]`
- **The critical sub-rule most people get wrong** `[Q-BOOK]`, verbatim Q&A:
  > *Q: What if the distance between the current price and the day's low is greater than the ADTR? Do
  > you use a stop at the ADTR distance instead?*
  > *A: No, I always want the stop at the day's low. If the low is more than the ADTR below the
  > current price, then **I wouldn't take the trade** because it would skew the risk/reward too much.*

  So the ADR constraint is a **trade filter, not a stop-placement rule**. You never tighten the stop
  to fit — you skip the trade. This single rule is what keeps the R-multiples large.
- *ADTR definition* `[Q-BOOK]`: average over N days (e.g. 10 or 20) of the daily true range, where
  true range = high (or prior close if higher) − low (or prior close if lower).

### 2.4 Exit (winner)

1. Sell **1/3 to 1/2** of the position into strength during the **first 3–5 days**. `[Q-BLOG]`,
   `[Q-BOOK]`
2. Move the stop on the remainder to **breakeven**. `[Q-BLOG]`
3. Trail the rest with the **10-day or 20-day MA**. Exit on the **first CLOSE below** it — not an
   intraday touch. `[Q-BLOG]`
4. **Which MA**: 10-day if the stock is fast or you're a beginner; 20-day if slower. `[Q-BLOG]`
   *"depends on how extended the stock is."* `[Q-BOOK]`

**Note the evolution.** In his earliest swing-trading years he took the whole profit in the first
3–5 day burst. Switching to *partial* profit + MA trail on the remainder *"was a pivotal decision"*
that preceded his best years. `[Q-BOOK]` But it has a named cost, in his words: *"the downside with
this method is that you never sell anything near the top… when the market tops, all your stocks can
go down to their stop points, and you can get a big drawdown."*

### 2.5 Advantages / expected return

- Highest frequency of the three setups in a bull market → most compounding opportunities.
- Purely technical → scannable, mechanical, no fundamental research required.
- *"In a bullish market it is very common to get moves that are 10-20x+ your initial risk if you are
  good at setup selection."* `[Q-BLOG]`
- Timeless and universal: verified over 100+ years, and in Japanese, Swedish, Indian markets.
  `[Q-BLOG]`

### 2.6 Disadvantages / risk

- **Win rate is "well below 50%"** `[Q-BOOK]` — false breakouts are the norm, not the exception.
  *"The trading strategy works on balance because the gains on winning trades will be far larger
  than the losses on losing trades."*
- Utterly dependent on market regime (§1).
- Psychologically taxing: a long string of small losses between winners invites rule-breaking.
- **Max risk per trade** = your risk budget, ~0.25–1% (§5).
- **Max *real* risk per trade [INFERRED]** = overnight gap. Position size is 10–20% of account, so a
  −30% overnight gap on a 20% position ≈ **−6% of account** in one night, ~6–24x the intended risk.
  The stop does not protect you between 4pm and 9:30am. This is the tail nobody budgets for.
- **Max portfolio risk**: correlated positions all stopping out together at a market top. Realised:
  ~$30M of the Nov 2021 drawdown was exactly this. `[Q-BOOK]`

---

## 3. Setup 2 — Episodic Pivot (EP)

The highest-payoff and highest-work setup. `[SB]` is far richer than `[Q-BLOG]` here — Bonde
invented it, and his selection criteria are much stricter than the popularised version.

### 3.1 Definition

An **event that forces the market to completely reassess a stock**, in a stock nobody was watching.

`[Q-BOOK]`: *"An episodic pivot trade will always be accompanied by a news item that makes the market
completely reassess the stock."*
`[SB]`: *"Episodic pivot is a catalyst-based setup… **it is not a chart pattern**, it is not
something which you see on a breakout scan."*

**Three required ingredients** `[Q-BOOK]`:
1. A **major news item** (the catalyst)
2. A **big gap up** — 10%+ `[Q-BLOG]`
3. A **huge volume increase** — ~10x average daily volume. If the volume isn't in pre-market it must
   arrive in the first 5–10 minutes. The best ones trade their entire average daily volume in the
   first 15–30 minutes. `[Q-BLOG]`, `[Q-BOOK]`

**Catalyst types** `[Q-BLOG]`: earnings and earnings guidance (his primary focus), government/
regulatory/political, biotech (trial results, FDA decisions), macro. Bonde's videos are almost
entirely about earnings.

**The structural filter — the part that separates EP from "earnings gap":** the stock must have been
**neglected**.

`[Q-BLOG]`: *"It's best if the stock has not rallied over the past 3–6 months. If the stock has
already made a big, multi-month move into the gap-up, is it really a surprise to the market?"*
`[Q-BOOK]`: *"Ideally, you want a stock that has been going sideways for a long time — months, even
years — and then suddenly, it has 10 times its average daily volume."*
`[SB]`: *"Especially if a stock has been going sideways and if there is a good game-changing
catalyst, then it can make a big move."*

**Where to hunt** `[Q-BOOK]`: technology, biotech, small caps. *"I'm not going to buy a utility
stock."* Sector themes matter — when a theme lights up (quantum computing Dec 2024, COVID/vaccine
2020, masks Feb 2020) you get several EPs at once, with leaders first and laggards chased after.

**A breakout from consolidation is NOT required** `[Q-BOOK]`: *"I prefer breakouts after a sideways
consolidation, but they are not a necessity."* The catalyst is the setup.

### 3.2 Bonde's explosiveness checklist — this is the real edge

This is the most operationally valuable table in all three sources. `[SB]`, video 3 (case study: PI /
Impinj, +28.65%):

| Factor | What you want | Why |
|---|---|---|
| Price action into earnings | **Sideways 2–3 months** (PI was +10–18%) | Not priced in |
| **Float** | **Small** (PI: 17.7M shares) | Supply constraint. Mega-caps physically cannot move like this |
| **Short interest** | **> 5 days to cover**, higher is better (PI: ~10 days) | *"those shorts are forced to cover on any good news"* |
| **Fund ownership** | **LOW** (PI: 318 funds) | Funds must chase *after* the move |
| Volume before catalyst | **Very low** | Nobody was watching |
| News flow before catalyst | **Very little** | Genuine neglect |
| **Analyst PT raises on the day** | **3+**, more is better (PI: 5) | Institutional validation |
| **Size of the surprise** | Guidance far above consensus (PI: guided 72–77c vs 19c ≈ 4x) | Market *must* reprice |
| **Market cap** | **< $10B**. Above ~$20B behaves differently | Below $10B explosive, above $20B slow |

Two sharp distinctions Bonde insists on:

1. **Analyst price-target raise ≠ analyst upgrade.** *"Analysts raise price targets when there is new
   information… game-changing."* And: *"the retail traders may not be paying attention to analyst
   price-target raises, but the traditional players do."*
2. **High fund ownership caps the upside.** ENPH with 1,700 funds owning it was *"institutional
   quality"* but *"unlikely"* to make a 250–300% move. PI with 318 funds could. Counter-intuitive:
   you want the *less* institutionally-validated name.

**Bonde's research stack, in order** `[SB]` video 2:
1. **The Fly** (free tier) — headline, numbers, after-hours reaction
2. **Zacks** (free) — earnings-surprise table for the day
3. **Earnings Whisper** — EPS surprise %, EPS growth %, revenue surprise %, revenue growth %
4. **MarketSmith / MarketSurge** — sales & earnings trend, profitability, **fund count, float, short
   interest**
5. **Fidelity → Compustat Company Research** — long sales history, margins, peer-group relative
   strength (*"relative to its peer group the stock is outperforming substantially"*)
6. **Analyst PT raises** — count them and size them against the current price

**Also required**: a **positive reaction in after-hours** itself. `[SB]`

**Payoff evidence** `[SB]`: FSLY +250% in 2 months (18M float) · GRWG +131% in 5 days then 300–500%
(15M float) · FTCH +700–800% from earnings · TEM more than doubled in weeks `[Q-BOOK]` · LAES +800%
in under 2 weeks `[Q-BOOK]` · SMCI Jan 2024 gap 10%+ on massive volume `[Q-BOOK]`.

**Calibration on strictness** `[SB]`: *"in this entire earnings season I just had **two stocks**
meeting my criteria… when I see on Twitter, or in other Discord groups, people find 5 EPs in a day
or 10 EPs in a day. So their criteria for defining EPs is really very broad — they are looking for
any earnings gap as an EP."* Also: *"for me, EP is something which should be capable of making a
50%-plus move."*

Take this seriously. If your scan is producing several EPs a day, **you are not trading this setup.**

### 3.3 Where the work happens

`[SB]`: **95% of EP work is done pre-market or post-market.** *"The chart pattern is the least
important thing for it."*

Nightly/morning workflow:
- Scan for stocks up **≥10% on high volume** `[Q-BOOK]` and pre-market gappers (`[SB]` runs TC2000
  with a "Up 3% or More with Earnings" scan plus ranked pre-market gainers).
- *"Ninety-nine percent of the stocks that come up in this type of screen will not be of interest."*
  `[Q-BOOK]`
- For each survivor: identify the catalyst → run the checklist above → decide which one is *the*
  trade.

### 3.4 Entry — four methods

Kullamägi uses one; Bonde uses four and picks by situation. `[SB]`: *"There is no one way to enter on
any EP."*

**Kullamägi's version** `[Q-BOOK]`: *"If the opening volume is large enough, I will buy on a move
above the high of the first 5-minute bar. Sometimes I need to wait longer to confirm the volume is
large enough, and I will buy on a move above the first 1-hour price bar. **I always buy into
strength.**"*

**Bonde's four methods** `[SB]` video 4:

| Method | When | Tradeoff |
|---|---|---|
| **OPG / market-on-open** | Very high conviction only; small or no gap | Guaranteed the open price, but you eat the entire opening shakeout. **Must be in before 9:28 and cannot be modified after** |
| **Delayed entry (~1 min)** — *his default* | Let the opening shakeout resolve, enter as it turns back up | Worse than the low, far better than the open. He still usually fills within the first minute |
| **Intraday lower timeframe** (1s/5s/1m/5m) | Day traders: opening-range breakout, shakeout buy, exhaustion | Requires day-trading skill |
| **Pre-market / after-hours on the print** | Large liquid names only. **He no longer uses it** | Best entry, but needs speed + a proper platform; pre-market is **limit orders only and stops don't behave normally** |

Three high-value entry insights from `[SB]`:

1. **The best EPs are the ones that DON'T gap much** — *"those are the ones which are not typically
   on everybody's radar."* A huge gap means everyone already sees it.
2. **Always check the last 2–4 earnings reactions on that specific stock** before choosing a method.
   Does this name habitually shake out at the open? (His TMDX and ASPN examples.) This is a
   per-stock behavioural fingerprint and it's cheap to check.
3. **Why the shakeout happens**: buyers are attracted, but so are sellers — holders who bought in
   anticipation, and fund selling. It resolves fast: *"the shakeout happens very quickly — in the
   first 30 seconds or 60, 50 seconds."*

**Capitalisation changes the playbook** `[SB]`:
- **< $10B** → explosive, enter on the day.
- **> $20B** → slow, tends to pull back after the event, gives a better **delayed-reaction entry** on
  a *later* day. His MU ($121B) and GOOGL examples: the earnings-day buyer got shaken out; the
  delayed-reaction buyer got paid. *"I don't need to enter Apple at the open, or even enter Apple
  today, to make money from Apple."*

### 3.5 Stop / cut-loss — **the sources conflict here**

| | Stop | Sizing implication |
|---|---|---|
| `[Q-BLOG]` / `[Q-BOOK]` | **Low of the day**, same as breakouts | Tight → normal size |
| `[SB]` | *"Most of the EP kind of trades are going to require you to have a much wider stop — in that case of **8 to 10 percent**"* | Wide → **cut size** |

Bonde's explicit remedy if you keep getting shaken out: **"drop the size… If you take a smaller size
you can use a wider stop."** And the honest caveat: *"even a 10 percent stop can sometimes shake you
out."*

**[INFERRED] Reconciliation**: these are the same rule expressed in different variables. Both hold
*risk in dollars* constant. Kullamägi holds the stop tight (LOD) and skips the trade if LOD > ADR;
Bonde holds the trade and shrinks the position until an 8–10% stop equals the same dollar risk.
Kullamägi's version trades fewer, cleaner setups at full size; Bonde's version trades more setups at
partial size. **Pick one per trade and write it down before entry — do not mix them mid-trade**
(entering at Kullamägi size and then widening to a Bonde stop is how a 0.5% risk becomes a 3% loss).

### 3.6 Exit

- `[Q-BOOK]`: same machinery as breakouts — partial profit into the first 3–5 day strength, stop to
  breakeven, then trail the remainder on a **close below the 10-day or 20-day MA**. His PTON example
  did exactly this on both the EP and the later breakout.
- `[Q-BLOG]`: *"Create your own sell rules. You can trail these with the 20- or 50-day moving
  average, or whatever you find to work the best."* Note the **50-day** appears here for EPs but never
  for breakouts — EPs are meant to be held longer.
- `[SB]`: an EP has *"a potential to make a bigger move for a couple of months, quarters, or even
  more."*

**Ideal hold: weeks to months.** This is not a day trade. `[Q-BOOK]`

### 3.7 The short-side / delayed-reaction EP

`[SB]` video 5 — a genuinely separate, lower-risk setup that is easy to overlook:

- **Do NOT short on the gap-down day.** *"Entering on the day of earnings itself can be a very high
  risk trade."*
- **Why**: traders who were short *in anticipation* of bad earnings cover into the gap, day traders
  pile on, and the stock **recovers** — often rallying 2–4 days.
- **The entry** is the next day, or after a weak 3–4 day bounce, **when it starts breaking down
  again.** Lower risk, tighter stop, with a real catalyst underneath it.
- Examples: SMTC (gap-down recovered; day-2 entry was the trade; −15–18% after) · NET (big miss,
  recovered on short covering, then fell) · CRDO (gapped down, went sideways, broke down −20%) ·
  W (catalyst, 3–4 day recovery, then short) · EYE.
- **Expect less**: *"on the short side you will have to be happy with smaller profit"* — the long side
  has unlimited upside, the short side does not.
- **The same delayed-reaction logic works on the long side.**

### 3.8 Advantages / disadvantages

**Advantages**
- Largest payoff distribution of the three: 50% to 800% moves.
- Very low workload *during* market hours once the pre-market work is done. `[Q-BOOK]`: *"Once you
  learn it, you need to do very little work to find these. You literally let them come to you."*
- Catalyst-driven → the reason for the move is knowable, which supports conviction through
  volatility (the thing Kullamägi lost when he stopped his chart reviews).
- Naturally scarce → forces patience.

**Disadvantages / risk**
- **Steep learning curve**: *"it takes 4–8 earnings seasons (1–2 years) to get good at this setup and
  understand it."* `[Q-BLOG]`
- Heavy nightly/pre-market research load, and needs paid data (MarketSmith/MarketSurge, Earnings
  Whisper, Fidelity/Compustat) to run Bonde's full checklist.
- The opening shakeout is *designed* to take you out.
- **Wide stop (Bonde) = large per-trade loss if you don't cut size correspondingly.** 8–10% on a
  full-size 15% position ≈ **1.2–1.5% of account** — at or above the top of the risk budget.
- **Overnight/multi-week gap risk** is the real tail. You hold for weeks, possibly through another
  earnings report. [INFERRED] If you intend to hold across the *next* print, size for a gap, not for
  a stop.
- Regime-dependent (§1).
- **Conviction failure is the documented failure mode**, not the stop: he liquidated LAES on the EP
  day because it *"closed a bit weak"* — it never hit his stop — and then it went +800% in under two
  weeks. `[Q-BOOK]`: *"a good lesson that I need to stick to my rules and not let my mental state
  influence trade execution."*

---

## 4. Setup 3 — Parabolic Short (and Parabolic Long)

### 4.1 Definition

*"Think of stocks as rubber bands, if they get really stretched short term, they can have powerful
snapbacks."* `[Q-BLOG]`

Shorting the exhaustion of a vertical, unsustainable advance — typically small-cap pump-and-dumps or
whatever sector is currently on fire.

**Required conditions** `[Q-BLOG]`:
- Up **50–100%+** in days/weeks (larger cap) or **300–1000%+** (smaller cap)
- Up **3–5+ days in a row**
- Either a long trend that accelerates into a blowoff, or a name that explodes from nowhere

**The A+ setup** `[Q-BOOK]`: *"the stock is up three or four days in a row with a total gain of at
least 300%."*

**The single most important rule in this setup** `[Q-BOOK]`:
> *"**The number of days is very important. I never go short on day one, no matter how much the
> stock is up.** I've seen stocks go up 1,000% in one day. I rarely short on day two. I usually wait
> for that third or fourth day. If you go short too early, you can end up with multiple mid-size
> losses. Then, when you finally nail it, you just end up making back previous losses."*

**How to identify a pump** `[Q-BOOK]`: scan for stocks up several hundred percent over a few days.
No filings, no news, not part of a sector theme → probably being pumped (Discord, X). But note: once
momentum exists, these move on *meaningless* news. The Dec 2024 quantum computing rally ran on news
that had been the same for three years; 2020 vaccine stocks ran 1,000% without having vaccines.

**Themes are the opportunity** `[Q-BOOK]`: *"You usually get several themes a year when a whole
sector lights up."* When that happens, small caps can trade billions of dollars a day — which is
what makes the short side actually tradeable at size. Critically: **the same theme produces EPs on
the way up and parabolic shorts on the way down, weeks apart.** LAES Dec 2024: EP on Dec 11, then
$2→$11 in five straight up days, peaking Dec 27, then collapsed. APT/LAKE Feb–Mar 2020: same
pattern.

**Chart evidence in the blog** — three examples, daily + 5-min:
- **$LAZR 2020**: $10 → $47 near-vertical in December; 5-min over Dec 8–11 shows the $48 peak, VWAP
  (dotted) failures, grind down to $30.
- **$AIG 2009**: 2008–09 downtrend to ~$6, then vertical squeeze to ~$36 in days; 5-min shows the
  $19→$40 spike, the crack, VWAP-area bounce near $32, then failure; then the giant reversal candle
  and drop to ~$19.
- **$AMTD 1999**: annotated **"300% (1500%)"** into the April top at ~$66 and **"−55%"** off it; 5-min
  Apr 13–21 shows the $56 peak, distribution, slide to ~$28.

### 4.2 Entry

Always **after a sign of weakness** — *"because you never know how far it can go."* `[Q-BOOK]`
Any of these `[Q-BLOG]`, `[Q-BOOK]`:
- Break of the **opening range lows** (1-min or 5-min)
- If it goes straight up from the open: wait for the **first red 5-min candle** / a break below a
  5-min bar
- **The VWAP fail** (the highest-quality version): wait for the first crack → let it bounce back into
  **VWAP** → if it fails there, enter or add. The fail = the first red 1- or 5-min candle into VWAP.

VWAP is *"the only intraday indicator I really use."* `[Q-BLOG]`

### 4.3 Stop / cut-loss

- **Stop = high of the day.** `[Q-BLOG]`, `[Q-BOOK]`
- On a VWAP-fail entry: **a reclaim of VWAP.** `[Q-BLOG]`
- *"The key is to get relatively tight and defined stops."* `[Q-BLOG]`

**NEVER add to a losing short.** His single most painful loss `[Q-BOOK]`: shorted an overextended
micro-cap, it went higher, he **shorted more**, had a mental stop and ignored it, and lost **40% of
his account in a couple of hours**. Two rules came out of it: never add to a loser, and **never short
day one.**

### 4.4 Exit

- **Target = the 10- and 20-day moving averages** — *"that's where these stocks usually bounce."*
  `[Q-BLOG]`
- This is a **target-based exit**, not a trailing one. Structurally different from the two long
  setups. Take the money at the MA.
- Realised example `[Q-BOOK]`: LAES shorted in the $10 area on day five, multi-day move to the $5
  area.

### 4.5 The Parabolic Long

`[Q-BLOG]`, and easy to miss: *"any time a successful parabolic short goes down 50–60%+ in a few
days, that's the premise for the long setup."*
- **Entry**: opening range highs, or the first green 5-min candle, or any upside range break if it
  doesn't rally out of the gate (it usually does).
- **Payoff**: *"These things can bounce 50–100% in a few days."*
- **Frequency**: *"not very common."*
- Chart evidence: **$GBTC 2017** — daily into the ~$38 December top; 5-min showing the flush to ~$11
  and the sharp ~$11→$27 snapback; then the wider daily to Feb 2018.

### 4.6 Advantages

- **The only regime-independent setup you have.** Works in bear markets, which is precisely when the
  other two must be switched off. `[Q-BOOK]`
- Higher win rate than breakouts *if* you wait for the A+ setups. `[Q-BLOG]`
- Fast: 2–10 day resolution.
- Comes pre-paired with the EP on the same tickers in the same theme — the research is already done.

### 4.7 Disadvantages / risk — **this is the dangerous one**

`[Q-BLOG]`: *"This is **by far the riskiest setup** if done wrong or if you have issues with not
obeying your stops."*
`[Q-BOOK]`: *"Sometimes, you can take several losses before you nail it. It's a very frustrating
method. **It is a strategy that can hurt you mentally and financially.** It's a type of trade I did
much more in my earlier days. Nowadays, I wait for the A+ setups, and they don't come around that
often."*

- **Lower payoff than the longs**: ~5–10x risk, vs 30–50x possible on breakouts/EPs. `[Q-BLOG]`
- **Multiple losses before the winner is normal** — and the winner may only repay them.
- **Risk is theoretically unbounded**, unlike a long. Concretely:
  - Kodak 2020: opened $18, hit **$60** in a day on a White House tweet. `[Q-BOOK]`
  - **Trading halts destroy your stop.** In the Kodak episode he could not exit: *"the stock went into
    an immediate trading halt. Then, when it started trading, I bought to cover, but I was only
    partially filled before trading was halted again."* Cost: **$1.5M**, from a fat-finger click.
  - **[INFERRED, not in the sources]** Short-specific frictions the sources never mention: hard-to-
    borrow fees on exactly these names, forced buy-ins when the borrow is recalled, and short-sale
    circuit breakers. Budget for them or the arithmetic is wrong.
- Requires being at the screen intraday — VWAP fails do not wait.
- **Realistic max risk per trade [INFERRED]**: not the HOD stop. A halt-and-gap through your stop on
  a 10% position that doubles = **−10% of account**. Size these smaller than longs and accept that
  the stop is aspirational, not guaranteed.

---

## 5. Risk & position sizing (unified)

### 5.1 The numbers

| Parameter | `[Q-BLOG]` (2021) | `[Q-BOOK]` (2025) |
|---|---|---|
| Risk per trade | **0.25–1%**, rarely > 1% | **≤ 0.5% typical, 1% max** |
| Risk when account was small (< a few $M) | 0.5–1.5% | — |
| Typical position size | **10–20% of account** | — |
| **Hard cap, single name overnight** | **30% of account** | — |
| Intraday position size | Can exceed 30% (no overnight gap risk) | — |
| Margin | — | Used ~half the time when things go well; **never 0% → full margin quickly — "weeks, if not months"** |

Note the risk budget **tightened** as the account grew (0.25–1.5% → ≤0.5–1%). Scale your own budget
the same way: the percentage should come *down* as capital goes up, not up.

### 5.2 The sizing formula the sources imply but never write out **[INFERRED]**

```
shares = (account × risk_%) / (entry − stop)

Then verify BOTH constraints before sending the order:
  1. (entry − stop) / entry  ≤  ADR%        → else SKIP the trade entirely (Kullamägi's rule)
  2. shares × entry          ≤  20% of account   (30% absolute cap overnight)

If constraint 2 binds first, you are position-capped, not risk-capped: your actual
risk is below budget. That is fine. Never solve it by widening the stop.
```

Worked example: $100,000 account, 0.5% risk = $500. Entry $50, LOD $47.50 → risk/share $2.50 → 200
shares = $10,000 = 10% of account. ✅ Stop is 5% wide, so this requires ADR ≥ 5%. If ADR is 3%, the
trade is **skipped**, not resized.

### 5.3 Expectancy — why a losing win rate wins **[INFERRED arithmetic]**

> Full derivation, the 30-trade distribution behind these numbers, and what happens when you remove
> the single best trade: see the **R primer** near the top of this document.

`[Q-BLOG]`: *"You can be wildly profitable with having just a **25–30% winrate**, it's all about
having small losses and big winners."*

With 30% wins, average win 4R, average loss 1R:
```
expectancy = (0.30 × 4R) − (0.70 × 1R) = 1.2R − 0.7R = +0.5R per trade
```
At 0.5% risk per trade that is **+0.25% of account per trade**. 200 trades a year → ~+50% before
compounding, and compounding is where the triple-digit years come from.

**The fragility of this**: the whole edge lives in the tail. Cut one 20R winner short and the
expectancy can go negative. This is the mathematical reason the "trail on the 10/20-day MA" rule
matters more than the entry rule, and why liquidating LAES early (§3.8) was a worse error than any
stop-out.

### 5.4 What actually caused the $60M loss — portfolio-level risk

None of it was individual-trade risk. `[Q-BOOK]`: *"Although the cumulative loss from November 2021
through mid-2022 was large, it was the result of **many small to mid-size losses. I didn't have any
large losses on individual trades.**"*

The mechanism, in sequence:
1. $3.5M → $36M in 2020 (~1,000%), then $36M → $105M, with $65M → $105M in **six weeks**.
2. *"It made me feel completely detached from reality… I started seeing trading as a video game,
   which I kept winning."*
3. At the peak: **$150M long exposure on $105M equity** = ~1.43x margin, in correlated momentum
   names. He remembers the number *"because I remember bragging about it to a friend."*
4. Market topped. ~$30M evaporated just retracing open profits to the stops — the known cost of the
   MA-trail exit (§2.4).
5. Then he **kept trading breakouts and EPs into a downtrend all through 2022**, against his own
   10/20 MA rule. Another ~$30M.
6. *"Finally, around mid-2022, I thought, 'This is a bear market. What the hell am I doing?'"* — nine
   months later.

**The two rules he extracted** `[Q-BOOK]`:
- *"If I am heavily long, and the market starts stalling — let's say the 10-day moving average turns
  down — then I should start sizing down and at least get off margin."*
- *"I've become aware that **my big drawdowns occur after especially good runs.** I'm much less
  aggressive than I used to be."*

That second one is the least intuitive and most valuable line in the book chapter. **Peak equity is a
risk signal, not a safety signal.**

---

## 6. The full comparison table

| | **Breakout** | **Episodic Pivot** | **Parabolic Short** |
|---|---|---|---|
| **Nature** | Technical continuation | Fundamental repricing | Technical mean reversion |
| **Direction** | Long | Long (short variant) | Short (long variant) |
| **Precondition** | Top 1–2% gainer 1/3/6-mo; 30–100% move then tightening consolidation (1–3 wks `[Q-BOOK]` / 2 wks–2 mo `[Q-BLOG]`) | Catalyst + 10%+ gap + ~10x volume + neglected 3–6 mo + small float/low funds/high SI/cap <$10B | Up 300%+ over 3–5 consecutive days (small cap) or 50–100% (large cap) |
| **Entry** | ORH of 1/5/30/60-min bar | ORH of 5-min or 60-min bar `[Q-BOOK]`; or delayed ~1 min after open `[SB]`; or OPG on high conviction | ORL, or first red 5-min candle, or **VWAP fail after the first crack** |
| **Stop** | **LOD**, and must be ≤ ADR or skip | **LOD** `[Q]` **or 8–10% with reduced size** `[SB]` | **HOD**, or VWAP reclaim |
| **Profit taking** | 1/3–1/2 in days 3–5 → stop to BE → trail close < 10/20 MA | Same; `[Q-BLOG]` also allows 20/50 MA | **Target the 10/20-day MA** and take it |
| **Hold** | 3–5 days to months | Weeks to months | 2–10 days |
| **Frequency** | High (bull market) | ~2 real ones per earnings season `[SB]` | Clusters, a few themes/year |
| **Win rate** | **Well below 50%** `[Q-BOOK]` | Not stated in any source | Higher on A+ only `[Q-BLOG]` |
| **Typical R** | 10–20x+ in bull mkt; 30–50x possible | The biggest moves (50–800%) | **5–10x** |
| **Regime filter** | **Required** | **Required** | **Not required** |
| **Effort: pre-market** | Moderate (scan + watchlist) | **Very high (95% of the work)** | Moderate (scan + wait) |
| **Effort: intraday** | Low–moderate | Low (one entry decision) | **High (VWAP, tape)** |
| **Main failure mode** | False breakouts; regime | Opening shakeout; **breaking conviction early** | **Shorting too early / adding to a loser** |
| **Max theoretical risk** | Stop distance × size | Stop distance × size (wider stop) | **Unbounded** |
| **Max realistic risk [INFERRED]** | Overnight gap: ~−6% acct | Multi-week/earnings gap | **Halt + squeeze through the stop: ~−10% acct** |
| **Learning time** | Months | **1–2 years / 4–8 earnings seasons** `[Q-BLOG]` | Long; expensive tuition |

---

## 7. The process discipline that made it work

Easy to skip, and Kullamägi attributes his post-2021 decline mostly to dropping these.

1. **The chart database.** An Evernote archive built over 7–8 years, 1000+ hours, thousands of
   examples of all three setups, going back decades and across international markets. `[Q-BLOG]`
2. **The monthly review ritual.** *"I used to scroll through that collection of charts every month to
   refresh my memory and reinforce what the best setups looked like. **I stopped doing that monthly
   review, and then when it came to putting on a trade, I didn't have the same conviction as I used
   to.**"* `[Q-BOOK]` — a direct causal claim from him: dropped review → lost conviction → missed
   trades and exited early.
3. **Only archive winners.** *"I want to look at the trades that worked to reinforce what I should
   look for. I don't see any point in looking at a failed setup."* `[Q-BOOK]` (See §8 — I think this
   is a mistake.)
4. **Verify everything yourself.** *"I confirmed every setup and every method I used… Does it really
   work? Is it something that happens only a few times per year, or hundreds of opportunities in a
   year?"* And: *"you can't just take a setup that someone else trades. Because if you start trading
   a setup you haven't fully researched, you won't have conviction in it, and as soon as a trade
   starts moving against you, you will panic."* `[Q-BOOK]`

   **This applies directly to this document.** Nothing here is tradeable until you've built your own
   sample of a few hundred examples per setup.
5. **Focus is a P&L input.** 2024 was a five-star EP year; he graded himself **D-minus** and blamed
   travel and distraction. *"Traveling, or any other distractions on market days, will hurt your
   returns."* `[Q-BOOK]`
6. **Cost structure matters.** Switching to a US broker cut his commissions ~90% and was one of the
   changes that turned him profitable. `[Q-BOOK]`
7. Recommended reading he names: William O'Neil, *How to Make Money in Stocks* — specifically the
   section of winning-stock charts going back to the early 1900s. `[Q-BOOK]`
8. Livermore, quoted at the close of `[Q-BLOG]`: *"There is nothing new on Wall Street or in stock
   speculation. What has happened in the past will happen again, and again, and again."*

**The four mistakes he sees most in other traders** `[Q-BOOK]`:
1. Having no setup at all.
2. Having a setup but **no situational awareness** — not knowing when it works and when it doesn't.
   *"No setup works all the time."*
3. Ignoring the intended stop. *"Some problems, like lacking a setup, can be fixed, but I don't know
   how you solve the problem of someone having difficulty taking losses."* His own fix: enter the
   protective stop simultaneously with the entry order — *"as long as the trader doesn't cancel the
   stop order before it gets hit."*
4. Position sizes too large for the account. *"If you risk 5% of your account on a trade, after only
   five losing trades, you are in a deep hole."*

---

## 8. Gaps in the source material — what I think is missing

The sources are strong on *setups* and weak on *system*. These are the holes I'd want closed before
risking money. Ranked by how likely each is to hurt you.

### 8.1 There is no portfolio heat limit — and this is the biggest hole

Every risk rule in both sources is **per-trade** (0.25–1%). Neither source states a limit on **total
open risk** or on **correlated exposure**. And this is precisely what broke him: $150M long across
correlated momentum names on $105M equity.

Per-trade risk limits are useless when 12 positions are the same trade. All three long setups select
for *the same characteristic* — high-momentum, high-beta, small/mid-cap names, often in the same
theme. Your effective position count is much lower than your nominal one.

**Suggested additions** (mine, not from the sources):
- **Total open risk cap**: sum of (entry − stop) × shares across all positions ≤ 3–5% of account.
- **Per-theme cap**: no more than N positions or X% of equity in one sector theme. When quantum
  computing or vaccines light up, you will *want* five of them. That is one trade, not five.
- **Gross exposure ladder** tied to the 10/20 MA state: e.g. ≤100% gross when both MAs rise, ≤50%
  when the 10 flattens, 0% new longs when 10 < 20.

### 8.2 No drawdown circuit breaker

Asked directly whether he has a rule to stop trading after losing X%, he says `[Q-BOOK]`: *"I never
had a rule like that. It's more of a feeling than a hard number. If things are not going well, I get
fed up and leave the computer."*

The feeling took **nine months** to fire in 2022. That is the single most expensive sentence in the
chapter, and he says as much himself.

**Suggested**: hard, pre-committed, written rules — e.g. −6% in a week or −10% in a month → risk per
trade halves; −15% → flat and no new positions for N days. Mechanical, not discretionary. The whole
point is that it must work when your judgment doesn't, because that is exactly when it's needed.

### 8.3 Only reviewing winners is survivorship bias

He archives only successful setups `[Q-BOOK]`. That builds pattern recognition for what a good setup
*looks like*, but gives you **no information about the base rate**. You cannot distinguish "this
pattern precedes a 300% move" from "this pattern occurs constantly and 300% moves follow 5% of the
time" if you only ever look at the 5%.

**Suggested**: keep the winners archive for conviction (it demonstrably works for him), but *also*
log every trade taken with setup type, R multiple, and regime state, so you can compute a real win
rate and expectancy per setup. Otherwise "well below 50%" and "25–30% is enough" stay as folklore
rather than *your* measured numbers — and you won't know when a setup has stopped working.

### 8.4 Gap risk is never quantified

Both long setups hold overnight, for weeks. The stop does not exist between 4:00pm and 9:30am. The
sources address this only obliquely, via the 30% single-name cap and *"Yes, you can [control
overnight risk]; it's called position sizing."* `[Q-BOOK]`

**Suggested**: size EPs and breakouts assuming the stop can be jumped. A useful discipline: ask
"what's a −25% gap on this position worth to my account?" and require the answer to be tolerable.
Explicitly decide, before entry, whether you will hold an EP across its *next* earnings print — that
is a coin flip with your accumulated profit, not a continuation of the original edge.

### 8.5 Short-side mechanics are missing entirely

Neither source mentions **borrow availability, hard-to-borrow fees, forced buy-ins, or short-sale
circuit breakers** — on exactly the small-cap parabolic names where all four bite hardest. Halts get
one mention, in the Kodak anecdote, where they cost $1.5M and made the stop unenforceable.

**Suggested**: before every parabolic short, check borrow cost and availability, and size assuming
your stop may not fill. Treat the HOD stop as an intention, not a guarantee.

### 8.6 No explicit "when NOT to trade a setup" checklist beyond the MA filter

The 10/20 MA gates the *market*. But there's no stated rule for: earnings inside the holding window,
low-liquidity names where your size moves the tape, illiquid options-driven names, index-rebalance
days, or FOMC/CPI days. `[Q-BOOK]` describes situational awareness as *the* thing traders lack, but
only supplies the one filter.

### 8.7 Bonde's data stack has a cost, and Kullamägi's version doesn't

To run the full explosiveness checklist you need MarketSmith/MarketSurge (float, short interest, fund
count), Earnings Whisper, and Fidelity/Compustat. Kullamägi's stated EP criteria — gap 10%+, big
volume, big growth numbers, a beat, no prior run — are all obtainable free.

**Suggested**: start with Kullamägi's cheap criteria to get frequency, and log the Bonde factors
(float / SI / fund count / cap / PT-raise count) for every trade you take. After 50–100 trades you'll
know empirically which factors earn their subscription cost on *your* trades, instead of paying for
all of them up front on faith.

### 8.8 No sizing rule for the parabolic short specifically

It is called *"by far the riskiest setup"* with unbounded downside and halt risk — and gets the same
0.25–1% risk budget as a breakout. Given that the stop is unenforceable, the effective risk is
strictly larger than for a long, so the position should be strictly smaller.

**Suggested**: risk half your normal budget on parabolic shorts, or size so a 2x adverse move (a
halt-and-reopen squeeze) is survivable rather than assuming the HOD stop fills.

### 8.9 Nothing on execution quality, slippage, or the cost of a 30%-win-rate strategy

At a <50% win rate you take many trades, so **slippage and commissions are a first-order tax**, not a
rounding error. He proves this himself: a 90% commission cut was one of the changes that made him
profitable `[Q-BOOK]`, yet neither source models it. Also unaddressed: entering on ORH means you are
buying the offer during the most volatile minute of the day. **[INFERRED]** Log slippage vs your
intended trigger price on every fill; if it averages more than ~10–15% of your intended stop
distance, the expectancy in §5.3 is materially overstated.

### 8.10 The scaling problem is never discussed

Everything in these sources was developed on an account going from $5K to $100M+. The setups select
for small floats and low liquidity — which is precisely where size stops working. He notes that
themes make small caps liquid enough to trade at size, but there is no guidance on what account size
breaks each setup. Not urgent at small size; worth knowing it's a ceiling.

### 8.11 A quieter point worth internalising

`[Q-BOOK]`, his advice to aspiring traders: *"Don't do it; you're probably not going to make it."*
He put in 60–80 hours a week for a decade, single, in his early 20s, no responsibilities. To someone
with a family offering an hour or two a day: *"I'm sorry, but you won't make it in trading."*

And: *"The methodology you use not only has to have an edge, but it also has to fit your personality
and beliefs."* Many people use methods that work and still lose money, because the method doesn't
work *for them*. If holding through a 20% pullback to a 10-day MA will make you sell at 2am, the
MA-trail exit is not your exit — and you should find that out on paper, not with size.

---

## 9. Where the sources disagree

Resolve these explicitly and write down your choice, per setup, before you trade. Don't discover
mid-trade that you're holding two incompatible rules.

| Topic | `[Q-BLOG]` 2021 | `[Q-BOOK]` 2025 | `[SB]` | Suggested resolution |
|---|---|---|---|---|
| **Breakout consolidation length** | 2 weeks – 2 months | **1–3 weeks** | — | Trust the later, tighter one; log both and measure |
| **EP stop width** | LOD | LOD | **8–10% with reduced size** | Same dollar risk either way (§3.5). Choose per trade, in writing, before entry |
| **EP entry** | ORH (1/5/60-min) | ORH of 5-min or 60-min | **Delayed ~1 min after the shakeout**; OPG on conviction | Bonde's is better-reasoned and better-evidenced for EP specifically. Kullamägi's is one rule reused across all setups |
| **Risk per trade** | 0.25–1% (0.5–1.5% when small) | **≤0.5%, max 1%** | — | Use the later, tighter numbers. Budget shrinks as capital grows |
| **EP trailing MA** | 20- or 50-day | 10- or 20-day | — | 10/20 for fast movers, 20/50 for the multi-month thesis EPs |
| **Whether EP needs a consolidation breakout** | Implied helpful | *"Not necessarily"* | Sideways base is a **core requirement** for explosiveness | The *neglect* is required; the *breakout* is not. Bonde's sideways-base requirement is about pricing-in, not chart shape |

---

## 10. Daily operating checklist

**Weekend / monthly**
- [ ] Scroll the setup archive (all three types). Rebuild pattern recognition. Non-negotiable — §7.2.
- [ ] Update measured win rate, average R, and expectancy per setup from the trade log (§8.3).
- [ ] Refresh the leading-stocks list: top 1–2% gainers over 1, 3, 6 months.

**Every evening / pre-market (this is where EPs are won — §3.3)**
- [ ] **Regime check: index 10-day vs 20-day.** Both up? If 10 < 20, no new longs. Full stop.
- [ ] Scan tonight's/this morning's earnings + pre-market gappers (≥10% on volume).
- [ ] For each survivor, run the explosiveness checklist (§3.2): catalyst · float · short interest ·
      fund count · prior 2–3 months sideways? · PT raises · surprise size · market cap.
- [ ] **Check that stock's last 2–4 earnings reactions** — does it shake out at the open? (§3.4)
- [ ] Pick *the* trade. Expect zero most days. Two per earnings season is Bonde's own count.
- [ ] Breakout watchlist: consolidations in leading names that are tightening.
- [ ] Parabolic short watchlist: anything up 3+ consecutive days and 300%+. **Not day one.**
- [ ] Pre-compute, per candidate: entry trigger, stop, **ADR check**, share count, dollar risk.

**At the open**
- [ ] Enter only at the pre-defined trigger. Buy strength.
- [ ] **Send the protective stop with the entry.** Then don't touch it. (§7, mistake #3)
- [ ] Verify: is the stop wider than ADR? → **skip, don't resize.**

**Managing**
- [ ] Days 3–5: take 1/3–1/2 off into strength, move the remaining stop to breakeven.
- [ ] Then: trail on a **close** below the 10/20-day MA. Not an intraday touch.
- [ ] Parabolic short: take profit at the 10/20-day MA target.
- [ ] Never add to a loser. Never cancel a stop. Never short day one.
- [ ] **After an exceptional run, cut size.** Peak equity is a warning, not a green light. (§5.4)
- [ ] If the index 10-day turns down while you're heavily long: **size down and get off margin.**
