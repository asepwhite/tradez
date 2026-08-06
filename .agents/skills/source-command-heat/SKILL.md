---
name: "source-command-heat"
description: "Portfolio heat — entry heat, give-back heat, theme concentration"
---

# source-command-heat

Use this skill when the user asks to run the migrated source command `heat`.

## Command Template

Run `uv run tradez heat` and present the result.

Then interpret it against §8.1:

- **Entry heat** is classic per-trade risk on positions still below breakeven. Suggested
  cap 3–5% of account.
- **Give-back heat** is unrealised profit exposed between price and the trailing stop.
  This is the number the source material never tracks, and it is the mechanism of the
  Nov 2021 drawdown — it grows silently *because you are winning*. Suggested cap 15–20%.
  If it is over, the response is to take a second partial off the winners, not to widen
  anything and not to hedge.
- **Theme concentration**: five names in one theme is one trade, not five.

If `config/positions.yml` is empty, say so and offer to add positions rather than
inventing any.
