# Backtest Results
**Last Updated:** `2026-12-31T14:04:48Z`

## Summary Table
| Strategy | Asset | TF | Time Span | Status | Trades | Win Rate | Profit Factor | Net Return | OOS Return | Max DD | Sharpe | Avg R:R |
| :--- | :--- | :--- | :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **NY Session Liquidity Sweep + MSS + FVG (EURUSD)** | `EURUSD=X` | 5m | 2020-01-01 to 2025-12-31 (6.0 yrs) | ❌ REJECTED | 931 | 36.41% | 0.82 | -44.67% | -20.72% | 51.22% | -1.18 | 1.32 |
| **NY Session Liquidity Sweep + MSS + FVG (GBPUSD)** | `GBPUSD=X` | 5m | 2020-01-01 to 2025-12-31 (6.0 yrs) | ❌ REJECTED | 941 | 32.09% | 0.7 | -51.89% | -18.53% | 52.82% | -1.58 | 1.41 |

## Strategy Rules & Details
### NY Session Liquidity Sweep + MSS + FVG (EURUSD) (`EURUSD=X` · 5m)
- **Status:** `REJECTED`
- **Time Span:** 2020-01-01 to 2025-12-31 (6.0 yrs)
- **Indicators:** Session Liquidity (PDL/Asia/London), 5m Internal MSS, 5m FVG / 50% EQ
- **Entry:** Sweep of untaken PDL/Asia/London level between 08:00-11:30 NY; 5m MSS within 16 bars; buy/sell limit at FVG or 50% impulse equilibrium (expires 14:00 NY).
- **Exit:** 2R Take Profit, sweep extreme +/- spread Stop Loss, or Friday 16:00 NY weekend close.
- **Stop Loss:** Below/above sweep extreme + spread buffer
- **Take Profit:** 2R (twice stop distance)

### NY Session Liquidity Sweep + MSS + FVG (GBPUSD) (`GBPUSD=X` · 5m)
- **Status:** `REJECTED`
- **Time Span:** 2020-01-01 to 2025-12-31 (6.0 yrs)
- **Indicators:** Session Liquidity (PDL/Asia/London), 5m Internal MSS, 5m FVG / 50% EQ
- **Entry:** Sweep of untaken PDL/Asia/London level between 08:00-11:30 NY; 5m MSS within 16 bars; buy/sell limit at FVG or 50% impulse equilibrium (expires 14:00 NY).
- **Exit:** 2R Take Profit, sweep extreme +/- spread Stop Loss, or Friday 16:00 NY weekend close.
- **Stop Loss:** Below/above sweep extreme + spread buffer
- **Take Profit:** 2R (twice stop distance)
