<sub>[Plan](../../../PLAN.md) · Review: [research/2026-12-10-tradingagents-review.md](../../../research/2026-12-10-tradingagents-review.md)</sub>

# TradingAgents in this project

[TradingAgents](https://github.com/davidchristianbettsjr-beep/tradingagents) is my fork of Tauric Research's open-source finance research agent (v1.0.2, Apache-2.0).
- You ask a question, and a main agent briefs four specialists (equity, macro, quant and risk), then answers with every figure sourced.
- **It researches and answers. It cannot place trades.**

*Educational, not financial advice.*

## How this project uses it (proposed in Phase 1b, pending my approval)

| Use | What for | Counts as evidence? |
|---|---|---|
| U1 Devil's advocate | Run its `thesis-review` skill on each new strategy idea before the spec is written | No. It's a second opinion for learning |
| U2 Checklist helper | `my-rules-check` (below) gathers events, earnings dates and "what could break it" for the R15 checklist | No. Code still checks R1–R14; the agent adds context |
| U3 Data source | Tauric's data API has point-in-time filings and financials and lists delisted securities. It might fix the survivorship bias that hurt Phase 2 | Only after coverage is checked |
| U4 Forward experiment | Record the agent's view on every paper-trade signal *before* entry, then compare approved vs vetoed trades | Forward only. An AI model's view can't be honestly backtested (see the review) |

## Running it

```bash
code/project/tradingagents/run.sh -p "Earnings preview for MSFT"
```

What the script does:
- Clones and builds the fork into `data/tradingagents/`.
- Keeps every session, memory file and config in `data/tradingagents/home`.
- Turns sync to the Tauric account **off**.
- Installs the skills from `skills/`.
- Everything under `data/` is git-ignored, so nothing it saves is committed.

**Keys (rule R20):** it needs either `TAURIC_API_KEY` (this covers both Tauric's AI model and its data) or a model provider's key such as `ANTHROPIC_API_KEY`.
- Keys come from the environment only, never from a file in this repo.
- In the cloud session, a key is saved as an environment secret through a secure form, and the network proxy adds it to requests. The container only ever holds a placeholder.

Without any key, it stops with "No model is set yet" (exit code 2).

## Skills

- [`skills/my-rules-check/SKILL.md`](skills/my-rules-check/SKILL.md) (draft): the context for one proposed paper trade under R1–R20, ending in a block to paste into the R15 checklist.
  - It is told **never** to recommend buying or selling. The strategy's rules decide.
