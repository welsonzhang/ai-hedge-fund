# RSI Lessons

> Short, actionable notes. Append newest entries at the top. Do not delete old lessons; strike through if obsolete.

### 2026-12-28 — Hard-winner > soft logistic on us20; 2025 still weak
- Context: us20 + 120d + 35% DD; switch logistic → zero weight when lookback ret ≤ 0.
- Lesson: Full-sample **+207.4%** vs soft **+193.9%** vs SPY **+98.1%** (Sharpe 1.26, Max DD 25.5%). Walk-forward beats SPY in 2021–24; **2025 trails** (+8.3% vs +18.0%). Sharper logistic (scale 0.05) did not help. Next edge is year-2025 / regime handling, not more temperature tuning.
- Apply when: choosing the next alpha tweak after us20 hard-winner.

### 2026-12-28 — Wider book: trade absolute return for Sharpe/DD
- Context: soft long-only momentum; universe 5→20 (`us20.yaml`); lookback 60→120; DD cap 50%→35%.
- Lesson: us20+120d → fund **+193.9%** vs SPY **+98.1%** (excess **+95.8%**, Sharpe **1.27**, Max DD **22.1%**). Trails 5-name absolute **+236%** but cuts DD ~20pp and lifts Sharpe. Monthly rebalance did not help. Same 120d on 5 names still **+232%** if DD cap stays 50%; **35% DD flatlines the 5-name path** (path DD ~40%). Prefer us20+35% as robustness champion; keep 5-name@50% as absolute-return reference.
- Apply when: next RSI slice after beat-SPY on a toy mega-cap set.

### 2026-12-28 — 20% DD stop was the SPY killer
- Context: soft long-only momentum; removed `halve_drawdown_pct` and raised `max_drawdown_pct` 20%→50%.
- Lesson: Same alpha went **+25.5%→+236.1%** vs SPY **+98.1%** (excess **+138%**, Sharpe 1.06, path Max DD **42.5%**). The old 20% hard-stop + 10% halve pinned the book in a mega-cap bull. Keep a hard cap, but size it above realistic path DD for the goal window; document the risk tradeoff.
- Apply when: beat-SPY verifies look “alpha-dead” near the configured max DD.

### 2026-12-28 — Long-only soft mom still trails SPY under tight DD
- Context: same 5y/universe/Futu; momentum → `long_only` + logistic weights (always some long weight, no shorts) with 20% DD / 10% halve.
- Lesson: Fund **+25.5%** vs L/S **+4.6%** vs SPY **+98.1%**. Dropping shorts helped; residual gap was risk policy, not only alpha.
- Apply when: interpreting long-only results that still miss SPY with tight stops.

### 2026-12-28 — Futu history cache must not nibble
- Context: 5y backtest hung; OpenD saw thousands of 1–2 day `request_history_kline` calls.
- Lesson: On cache miss, pull `pad(start)..completed_through()` once per symbol. Never extend `hi` by a single session. Clear `~/.hedge-fund/cache/data` after bad pulls.
- Apply when: any Futu/OpenD `DataClient` change or slow backtest.

### 2026-12-28 — Naive L/S momentum vs SPY bull
- Context: `sim-1m` momentum · AAPL/MSFT/NVDA/GOOGL/AMZN · 2021-01-04→2025-12-31 · Futu.
- Lesson: Fund **+4.6%** vs SPY **+98.1%** (excess **-93.5%**). Long/short on mega-caps in a strong bull gets crushed by shorts + turnover ($1M → ~$1.05M NAV). Beating SPY needs a different edge (long-biased, broader universe, factor mix, or lower turnover)—not raw 60d L/S momentum on 5 names.
- Apply when: choosing the next RSI alpha/policy slice for the beat-SPY goal.
