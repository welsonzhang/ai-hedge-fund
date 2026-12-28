# RSI Lessons

> Short, actionable notes. Append newest entries at the top. Do not delete old lessons; strike through if obsolete.

### 2026-12-28 — Long-only soft mom still trails SPY; risk caps next
- Context: same 5y/universe/Futu; momentum → `long_only` + logistic weights (always some long weight, no shorts).
- Lesson: Fund **+25.5%** vs L/S **+4.6%** vs SPY **+98.1%**. Dropping shorts + avoiding cash-flat losers helped, but Max DD still ~20.6% against a **20%** hard cap — circuit breakers / halving likely dominate residual drag. Next: risk-policy diagnostic before widening universe.
- Apply when: choosing the next beat-SPY slice after long-only momentum.

### 2026-12-28 — Futu history cache must not nibble
- Context: 5y backtest hung; OpenD saw thousands of 1–2 day `request_history_kline` calls.
- Lesson: On cache miss, pull `pad(start)..completed_through()` once per symbol. Never extend `hi` by a single session. Clear `~/.hedge-fund/cache/data` after bad pulls.
- Apply when: any Futu/OpenD `DataClient` change or slow backtest.

### 2026-12-28 — Naive L/S momentum vs SPY bull
- Context: `sim-1m` momentum · AAPL/MSFT/NVDA/GOOGL/AMZN · 2021-01-04→2025-12-31 · Futu.
- Lesson: Fund **+4.6%** vs SPY **+98.1%** (excess **-93.5%**). Long/short on mega-caps in a strong bull gets crushed by shorts + turnover ($1M → ~$1.05M NAV). Beating SPY needs a different edge (long-biased, broader universe, factor mix, or lower turnover)—not raw 60d L/S momentum on 5 names.
- Apply when: choosing the next RSI alpha/policy slice for the beat-SPY goal.
