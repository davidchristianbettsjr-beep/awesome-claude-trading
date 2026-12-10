<sub>[Research](README.md) · [Phase 1b summary](2026-12-10-phase1b-summary.md) · Integration: [code/project/tradingagents/](../code/project/tradingagents/README.md)</sub>

# TradingAgents: what it is and how it fits this project (2026-12-10)

**In one line:** a well-built AI research assistant for markets. It is useful for checking our thinking and filling in the pre-trade checklist. It is **not** an edge we can measure yet, because an AI model's past calls can't be honestly backtested.

*Educational, not financial advice.*

## What it is

My fork, [davidchristianbettsjr-beep/TradingAgents](https://github.com/davidchristianbettsjr-beep/TradingAgents), is Tauric Research's v1.0.2: a TypeScript terminal app (Apache-2.0).

- **How it works:** you type a question. A main agent plans the research, calls data and compute tools, and briefs up to four specialists:
  - **Equity Research:** statements, filings, estimates, valuation, news.
  - **Macro Strategy:** growth, inflation, rates, sectors.
  - **Quant Research:** returns, volatility, correlation, technicals.
  - **Risk Analysis:** drawdowns, balance sheet, events ahead.
- **Skills:** 16 built-in methods, e.g. `earnings-preview`, `risk-assessment` and `thesis-review` (a devil's advocate plus a pre-mortem). You can add your own agents and skills as Markdown files.
- **Sources:** every figure in an answer is numbered and sourced, with its date.
- **Models:** Tauric's own, or OpenAI, Anthropic, Google, DeepSeek, OpenRouter, a ChatGPT plan, or a self-hosted server.
- **Data:**
  - Without a Tauric key: only Yahoo prices and Polymarket odds.
  - With one: filings, statements, news, estimates, insider transactions and more, from Tauric's API.
- **Memory:** an append-only log of the ratings it reaches (Buy … Sell). After 5 trading sessions it records how the stock did against SPY. That's a built-in *forward* test record.
- **Safety:**
  - **It cannot place trades** (the README says so, and there is no broker code).
  - Session sync to a Tauric account is off until you turn it on.
  - Keys are read from environment variables or a private credentials file.

**Checked here (2026-12-10):**
- It builds from source with Node 22 and runs.
- Without a key it stops with "No model is set yet".
- [`run.sh`](../code/project/tradingagents/run.sh) builds it into the git-ignored `data/` folder, forces sync off and installs our skill.

## How good is the evidence that it trades well?

**Thin, and the reason is instructive.**

The [TradingAgents paper](https://arxiv.org/abs/2412.20138) (Xiao, Sun, Luo, Wang; an earlier, Python version of the framework) reports:

| | AAPL | GOOGL | AMZN |
|---|---:|---:|---:|
| TradingAgents cumulative return | +26.6% | +24.4% | +23.2% |
| Sharpe ratio | 8.21 | 6.39 | 5.60 |
| Buy-and-hold cumulative return | −5.2% | +7.8% | +17.1% |

Why this doesn't convince me:

1. **One short window.** The whole test ran from 1 January to 29 March 2024: three months, three large stocks. The authors explain this was due to cost ("11 LLM calls & 20+ tool calls" per decision).
2. **The authors flag it themselves.** In a footnote they say the highest Sharpe "exceeds our expected empirical range". For scale: a Sharpe above 2 sustained over years is rare even for professional funds.
3. **No trading costs, and no count of trades.** Our Phase 2 showed costs alone can turn a small edge into a loss.
4. **The t-stat rule is misleading here.** t ≈ Sharpe × √years gives 8.21 × √0.24 ≈ 4. But that rule assumes many independent bets. Being in or out of three stocks a few times in one quarter is only a handful of decisions, and a handful of good calls in one calm quarter can be luck.

## Why we can't backtest an AI analyst the way we tested S1–S4

**Look-ahead bias.** An AI model is trained on text up to its cutoff date, so it may *remember* what happened after the dates we ask it about. Ask it in 2026 to judge Apple "as of March 2024", and it may already know how Apple's next earnings went. Researchers disagree on how big the effect is, but none treat it as zero:

| Study | Finding |
|---|---|
| [Glasserman & Lin (2023)](https://arxiv.org/abs/2309.17322) | Knowing the company's name *distracted* GPT more than look-ahead helped. Removing names improved its predictions |
| [Gao, Jiang & Yan (2025)](https://arxiv.org/abs/2512.23847) | A statistical test for memorisation. Memorisation "substantially amplifies" the apparent predictive power of LLM forecasts |
| [Li, Wang & Ma (EMNLP 2026)](https://aclanthology.org/2026.emnlp-main.510/) | Correcting for memorisation cut in-sample backtest returns by up to 67% on memorised dates |
| [ChronoBERT (2025)](https://ar5iv.labs.arxiv.org/html/2502.21206) | With models trained only on data up to each date, the effect on news-based prediction was modest |

**What this means for us:**
- Every period we'd want to test (2014–2026) is inside the training data of any current model.
- So the only clean test is **forward**: record the agent's view *before* the outcome is known, then wait. That's what its memory log does, and what our paper trading would do.
- Tauric's data API does support "as known at" dates for filings, financials and theses, which makes the *data* point-in-time. But that doesn't fix the *model's* memory.

**Related evidence on AI news signals:** [Lopez-Lira & Tang](https://arxiv.org/abs/2304.07619) found ChatGPT's scores of news headlines predicted **next-day** returns.
- The effect was stronger in small stocks and after bad news.
- Their latest version reports that the strategy's returns decline as LLM use spreads.
- Both features clash with your rules: R12 means a minimum 2-day hold, and R10 means liquid stocks only.

## What Tauric's data could fix (needs a key to verify)

Phase 2's biggest data problem was survivorship: delisted companies vanish from Yahoo. Tauric's API documentation (`src/data/tauric/openapi.json` in the fork) says:
- `/v1/instruments?coverage=all` "adds delisted securities".
- Filings, financials and insider transactions take `known_at`: "only filings accepted at or before it".
- News can be filtered by date and carries sentiment and impact tags.
- Its own AI-written theses can be read "as published at or before" a date. That would be an archive of an AI's views written at the time, so it's honest point-in-time data, however short it is.
- **Limit:** insider transactions cover only the latest 12 months.

**Unknown until we have a key:**
- How far back stock prices go.
- Whether delisted stocks have price history.
- How far back news goes.

These are the first things to check, because the answers decide whether the stock-level ideas in Phase 1b can be tested without survivorship bias.

## Cost

- Tauric doesn't publish prices (tauric.ai/pricing returns "not found"). You'd see them at sign-up.
- The paper's version used 11 model calls and over 20 tool calls per decision, so one analysis is not cheap.
- That's fine for a few signals a week. It isn't practical for scanning hundreds of stocks a day.

## Fit with your rules

| Rule | Fit |
|---|---|
| R17 (no live trading without approval) | Fine: it cannot trade |
| R20 (no secrets in the repo) | Keys from environment only; its own files live under git-ignored `data/` |
| R15 (pre-trade checklist) | Good fit for "What news or event could break the thesis", via the draft `my-rules-check` skill |
| G2 (must beat SPY in backtest **and** paper) | **Conflict.** An AI-agent strategy can't have an honest backtest, so under G2 as written it can never qualify. That's your decision, not mine (see the Phase 1b summary) |

## My recommendation

1. **Use it now as a tutor and devil's advocate (U1).** Run `thesis-review` on each Phase 2b idea before the spec is written. It's cheap and good for learning. It's not evidence.
2. **Use it in Phase 3 as a checklist helper (U2).** Code still decides every rule check; the agent adds dated context.
3. **With a key, first check Tauric's data coverage (U3).** If delisted prices are there, it may be the fix for survivorship bias.
4. **Only as a pre-registered forward experiment (U4):**
   - On each paper signal of a stock-level strategy, record the agent's view before entry.
   - Trade every signal on paper regardless of its view.
   - Compare the "agreed" and "disagreed" trades after enough of them.
   - Never let it decide trades on its own judgement until that comparison says it helps.

## Sources

- [TradingAgents paper, arXiv 2412.20138](https://arxiv.org/abs/2412.20138) (HTML v4 read for the test window, models and Table 1)
- [Glasserman & Lin, arXiv 2309.17322](https://arxiv.org/abs/2309.17322)
- [Gao, Jiang & Yan, arXiv 2512.23847](https://arxiv.org/abs/2512.23847)
- [Li, Wang & Ma, EMNLP 2026](https://aclanthology.org/2026.emnlp-main.510/)
- [ChronoBERT, arXiv 2502.21206](https://ar5iv.labs.arxiv.org/html/2502.21206)
- [Lopez-Lira & Tang, arXiv 2304.07619](https://arxiv.org/abs/2304.07619)
- The fork's own docs and source: `README.md`, `docs/*.md`, `src/data/tauric/openapi.json`, `src/engine/settlement.ts`
