---
description: Research an EP candidate's catalyst and write the agent assessment block
argument-hint: "<TICKER> [more tickers...]"
allowed-tools: Bash(uv run:*), Read, Write, Edit, WebSearch, WebFetch, Glob, Grep
---

Use the **ep-research** skill to research: `$ARGUMENTS`

For each ticker:

1. Read its record from the newest file in `data/candidates/` to get the mechanical facts
   the screener already established. **Do not recompute them.**
2. Follow the ep-research skill: find the actual release, judge whether the catalyst is a
   genuine repricing, weigh guidance against consensus, count same-day analyst
   price-target raises, and check theme membership against the rest of today's set.
3. Write the `agent` block into that candidate's entry in the JSON, then summarise.

If no ticker is given, dossier the top EP candidates from the newest candidate file, up to
`ep.dossier_top_n` in `config/screener.yml`.

Grade honestly. Most candidates are C or D — an earnings gap is not an EP.
