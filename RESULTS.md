# Backtest Results
**Last Updated:** `2027-01-02T14:10:36Z`

## Summary Table
| Strategy | Asset | TF | Time Span | Status | Trades | Win Rate | Profit Factor | Net Return | OOS Return | Max DD | Sharpe | Avg R:R |
| :--- | :--- | :--- | :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Session Liquidity Sweep + MSS + FVG Limit (EURUSD 15m)** | `EURUSD=X` | 15m | 2020-01-01 to 2025-12-31 (6.0 yrs) | ❌ REJECTED | 178 | 30.34% | 0.61 | -15.32% | -1.13% | 19.38% | -0.8 | 1.51 |
| **Session Liquidity Sweep + MSS + FVG Limit (EURUSD 30m)** | `EURUSD=X` | 30m | 2020-01-01 to 2025-12-31 (6.0 yrs) | ❌ REJECTED | 86 | 38.37% | 1.43 | 5.19% | -1.45% | 3.98% | 0.31 | 2.03 |
| **Session Liquidity Sweep + MSS + FVG Limit (GBPUSD 15m)** | `GBPUSD=X` | 15m | 2020-01-01 to 2025-12-31 (6.0 yrs) | ❌ REJECTED | 173 | 28.32% | 0.96 | -8.01% | -5.07% | 9.74% | -0.41 | 2.04 |
| **Session Liquidity Sweep + MSS + FVG Limit (GBPUSD 30m)** | `GBPUSD=X` | 30m | 2020-01-01 to 2025-12-31 (6.0 yrs) | ❌ REJECTED | 103 | 38.83% | 1.16 | 1.46% | 0.36% | 8.31% | 0.09 | 1.67 |

## Strategy Rules & Details
### Session Liquidity Sweep + MSS + FVG Limit (EURUSD 15m) (`EURUSD=X` · 15m)
- **Status:** `REJECTED`
- **Time Span:** 2020-01-01 to 2025-12-31 (6.0 yrs)
- **Indicators:** 1H Swing Bias, Session Liquidity (PDL/Asia/London), 15m Internal MSS, 15m FVG
- **Entry:** Sweep of untaken PDL/Asia/London level during London (02:00-05:00 NY) or NY (08:00-11:30 NY) killzone aligned with 1H bias; 15m MSS within 90 mins + FVG retracement limit order (90-min expiry).
- **Exit:** Fixed 2.0R Take Profit (locked to actual fill price), sweep extreme +/- spread Stop Loss, or Friday 16:00 NY weekend close.
- **Stop Loss:** Below/above sweep extreme +/- spread buffer (min 7 pips, max 60 pips)
- **Take Profit:** Fixed 2.0R (2.0x actual stop distance)

### Session Liquidity Sweep + MSS + FVG Limit (EURUSD 30m) (`EURUSD=X` · 30m)
- **Status:** `REJECTED`
- **Time Span:** 2020-01-01 to 2025-12-31 (6.0 yrs)
- **Indicators:** 1H Swing Bias, Session Liquidity (PDL/Asia/London), 30m Internal MSS, 30m FVG
- **Entry:** Sweep of untaken PDL/Asia/London level during London (02:00-05:00 NY) or NY (08:00-11:30 NY) killzone aligned with 1H bias; 30m MSS within 90 mins + FVG retracement limit order (90-min expiry).
- **Exit:** Fixed 2.0R Take Profit (locked to actual fill price), sweep extreme +/- spread Stop Loss, or Friday 16:00 NY weekend close.
- **Stop Loss:** Below/above sweep extreme +/- spread buffer (min 7 pips, max 60 pips)
- **Take Profit:** Fixed 2.0R (2.0x actual stop distance)

### Session Liquidity Sweep + MSS + FVG Limit (GBPUSD 15m) (`GBPUSD=X` · 15m)
- **Status:** `REJECTED`
- **Time Span:** 2020-01-01 to 2025-12-31 (6.0 yrs)
- **Indicators:** 1H Swing Bias, Session Liquidity (PDL/Asia/London), 15m Internal MSS, 15m FVG
- **Entry:** Sweep of untaken PDL/Asia/London level during London (02:00-05:00 NY) or NY (08:00-11:30 NY) killzone aligned with 1H bias; 15m MSS within 90 mins + FVG retracement limit order (90-min expiry).
- **Exit:** Fixed 2.0R Take Profit (locked to actual fill price), sweep extreme +/- spread Stop Loss, or Friday 16:00 NY weekend close.
- **Stop Loss:** Below/above sweep extreme +/- spread buffer (min 8 pips, max 67.5 pips)
- **Take Profit:** Fixed 2.0R (2.0x actual stop distance)

### Session Liquidity Sweep + MSS + FVG Limit (GBPUSD 30m) (`GBPUSD=X` · 30m)
- **Status:** `REJECTED`
- **Time Span:** 2020-01-01 to 2025-12-31 (6.0 yrs)
- **Indicators:** 1H Swing Bias, Session Liquidity (PDL/Asia/London), 30m Internal MSS, 30m FVG
- **Entry:** Sweep of untaken PDL/Asia/London level during London (02:00-05:00 NY) or NY (08:00-11:30 NY) killzone aligned with 1H bias; 30m MSS within 90 mins + FVG retracement limit order (90-min expiry).
- **Exit:** Fixed 2.0R Take Profit (locked to actual fill price), sweep extreme +/- spread Stop Loss, or Friday 16:00 NY weekend close.
- **Stop Loss:** Below/above sweep extreme +/- spread buffer (min 8 pips, max 67.5 pips)
- **Take Profit:** Fixed 2.0R (2.0x actual stop distance)
