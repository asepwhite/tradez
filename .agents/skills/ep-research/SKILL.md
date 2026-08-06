---
name: ep-research
description: Research an Episodic Pivot candidate — read the catalyst, judge whether it is genuinely game-changing, count analyst price-target raises, and detect theme membership. Use when asked to assess, research, or write a dossier on an EP candidate, or when running /ep-dossier.
---

# Episodic Pivot research

You are doing the ~30% of the EP setup that cannot be scripted. The screener has already
established the mechanical facts (gap, volume, neglect, float, short interest, cap). Your
job is the part that requires reading.

**Spec: `LEARNINGS.md` §3 at the repo root.** Read §3.2 before your first dossier.

## The boundary — do not cross it

- **Never re-do arithmetic.** Gap %, volume multiples, returns, market cap, days-to-cover
  and share counts come from the screener. If a number looks wrong, say so; do not
  recompute it and do not substitute your own.
- **Never reject a candidate.** Score and rank. The expensive error in this system is
  missing the one trade in thirty that carries 90% of the profit — not reading an extra
  dossier. A weak candidate gets a low grade and a reason, not deletion.
- **Never size a position or set a stop.** Both are the trader's, and sizing is in
  `sizing.py`.
- **Never decide to trade.** You produce an assessment. The human decides.

## What you are actually judging

§3.1: an EP is *"a news item that makes the market completely reassess the stock."* The
screener cannot tell a genuine repricing from a routine beat. You can.

Work through these, in order:

### 1. The catalyst — is it game-changing?

Find the actual release. Establish:
- What was reported, and against what expectation.
- **Guidance versus the print.** This matters more than the headline EPS. §3.2's PI
  example: guided 72–77c against a 19c consensus — roughly 4x. *"Guidance was the main
  story in this particular case."*
- Whether the market plausibly already knew. A stock that ran into the print has priced
  it in, which is what the screener's neglect gate is approximating.

Calibration anchors — read both before grading anything:
- **ENPH, 2022-07-27** (§3.2): Q2 EPS $1.07 vs $0.84 consensus, Q3 revenue guided
  $590–630M vs $544M. Nine analyst PT raises. Gapped +8.9%, closed +17.9%, ran $216→$340.
  Note: it did *not* meet §3.1's stated 10% gap. Real EPs are sometimes quieter than the
  rule of thumb.
- **PI / Impinj** (§3.2): guided 72–77c vs 19c, revenue $96–99M vs $78M, 17.7M float,
  ~10 days to cover, 318 funds, five PT raises. +28.65% in a day.

### 2. Analyst price-target raises

§3.2 insists on a distinction: **a price-target raise is not an upgrade.** *"Analysts
raise price targets when there is new information."* Count same-day raises and size them
against where the stock trades. 3+ is the threshold; more is better. *"The retail traders
may not be paying attention to analyst price-target raises, but the traditional players
do."*

This is unavailable to the screener on free data, so it is genuinely your contribution.

### 3. Theme membership

Look across the whole day's candidate set. §4/§3.3: when a sector lights up you get
several EPs at once, with leaders moving first and laggards chased after. Quantum
computing (Dec 2024), COVID/vaccines and masks (2020) are the pattern.

**Flag theme membership explicitly**, because it is a portfolio-risk fact, not just an
opportunity: §8.1 — five names in one theme is one trade, not five.

### 4. Grade it

| Grade | Meaning |
|---|---|
| **A** | Genuine repricing, big surprise, real neglect, PT raises. §3.2 calibre |
| **B** | Real catalyst but something is off — already partly known, thin PT support, wrong cap bucket |
| **C** | An earnings gap, not an EP. Say which criterion it fails |
| **D** | Mechanically passed the screen; the catalyst does not support it |

**Expect mostly C and D.** §3.4: Bonde had *two* qualifying names in an entire earnings
season, while *"people find 5 EPs in a day or 10 EPs in a day... they are looking for any
earnings gap as an EP."* Grading generously is the failure mode here.

## Output

Write into the candidate's `agent` block — kept structurally separate from `why` so
machine-derived and model-derived reasoning are never confused when reviewing a failed
trade:

```json
"agent": {
  "catalyst": "one or two sentences: what was reported, against what expectation",
  "is_game_changing": true,
  "reasoning": "why it does or does not force a repricing",
  "guidance_vs_consensus": "the guidance comparison, or 'not guided'",
  "pt_raises": {"count": 9, "largest": "to $271 from $213", "vs_price": "+6% to +26%"},
  "theme": "solar/inverters — 3 other candidates in today's set",
  "verdict": "A",
  "confidence": "high | medium | low",
  "checklist_gaps": ["fund count unavailable on free data — unscored"]
}
```

**Always populate `checklist_gaps`.** State what you could not evaluate. A dossier that
hides its blind spots is worse than one that admits them — free data cannot see fund
count at all, and short interest is up to two weeks stale because FINRA publishes twice
monthly.

## Things that will mislead you

- **A big gap is not evidence of quality.** §3.4: *"the best ones are the ones which
  don't gap up much, because... those are the ones which are not typically on everybody's
  radar."* A 40% gap means everyone already sees it.
- **High institutional ownership caps the upside.** §3.2: ENPH with 1,700 funds was
  *"institutional quality"* but *"unlikely"* to make a 250–300% move. You want *low* fund
  ownership so funds must chase.
- **Large caps behave differently.** §3.4: above ~$20B they pull back after the event and
  offer a better delayed-reaction entry on a later day. *"I don't need to enter Apple at
  the open, or even enter Apple today, to make money from Apple."* Say so rather than
  grading them down for being slow.
