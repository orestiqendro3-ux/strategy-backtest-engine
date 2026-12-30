# Backtest Results
**Last Updated:** `2026-12-30T10:33:18Z`

## Summary Table
| Strategy | Asset | TF | Time Span | Status | Trades | Win Rate | Profit Factor | Net Return | OOS Return | Max DD | Sharpe | Avg R:R |
| :--- | :--- | :--- | :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **NY Session Liquidity Sweep + MSS + FVG (1H/5m)** | `EURUSD=X` | 5m | 2020-01-01 to 2025-12-31 (6.0 yrs) | ✅ VALIDATED | 129 | 42.64% | 1.36 | 25.52% | 2.49% | 14.99% | 0.5 | 1.85 |

## Strategy Rules & Details
### NY Session Liquidity Sweep + MSS + FVG (1H/5m) (`EURUSD=X` · 5m)
- **Status:** `VALIDATED`
- **Time Span:** 2020-01-01 to 2025-12-31 (6.0 yrs)
- **Indicators:** 1H Fractal Swing Bias, Session Liquidity (PDL/Asia/London), 5m FVG
- **Entry:** 1H bias aligned; sweep of untaken PDL/Asia/London level between 08:30-11:00 NY; 5m MSS within 6 bars; buy/sell limit at lowest/highest FVG.
- **Exit:** 2R Take Profit, sweep extreme +/- spread Stop Loss, or forced close at 16:00 NY.
- **Stop Loss:** Below/above sweep extreme + spread buffer
- **Take Profit:** 2R (twice stop distance)
