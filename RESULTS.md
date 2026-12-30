# Backtest Results
**Last Updated:** `2026-12-30T10:09:05Z`

## Summary Table
| Strategy | Asset | TF | Time Span | Status | Trades | Win Rate | Profit Factor | Net Return | OOS Return | Max DD | Sharpe | Avg R:R |
| :--- | :--- | :--- | :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **NY Session Liquidity Sweep + MSS + FVG (1H/5m)** | `EURUSD=X` | 5m | 2020-01-01 to 2025-12-31 (6.0 yrs) | ❌ REJECTED | 39 | 41.03% | 0.94 | -5.86% | -0.17% | 10.1% | -0.23 | 1.12 |

## Strategy Rules & Details
### NY Session Liquidity Sweep + MSS + FVG (1H/5m) (`EURUSD=X` · 5m)
- **Status:** `REJECTED`
- **Time Span:** 2020-01-01 to 2025-12-31 (6.0 yrs)
- **Indicators:** 1H Fractal Swing Bias, Session Liquidity (PDL/Asia/London), 5m FVG
- **Entry:** 1H bias aligned; sweep of untaken PDL/Asia/London level between 08:30-11:00 NY; 5m MSS within 6 bars; buy/sell limit at lowest/highest FVG.
- **Exit:** 2R Take Profit, sweep extreme +/- spread Stop Loss, or forced close at 16:00 NY.
- **Stop Loss:** Below/above sweep extreme + spread buffer
- **Take Profit:** 2R (twice stop distance)
