# Backtest Results
**Last Updated:** `2027-01-02T13:57:51Z`

## Summary Table
| Strategy | Asset | TF | Time Span | Status | Trades | Win Rate | Profit Factor | Net Return | OOS Return | Max DD | Sharpe | Avg R:R |
| :--- | :--- | :--- | :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Session Liquidity Sweep + MSS + FVG Limit (EURUSD 15m)** | `EURUSD=X` | 15m | 2020-01-01 to 2025-12-31 (6.0 yrs) | ❌ REJECTED | 37 | 40.54% | 1.78 | 3.57% | 2.88% | 2.52% | 0.41 | 2.22 |
| **Session Liquidity Sweep + MSS + FVG Limit (EURUSD 30m)** | `EURUSD=X` | 30m | 2020-01-01 to 2025-12-31 (6.0 yrs) | ❌ REJECTED | 14 | 28.57% | 1.8 | 0.98% | -0.85% | 1.58% | 0.16 | 3.3 |
| **Session Liquidity Sweep + MSS + FVG Limit (GBPUSD 15m)** | `GBPUSD=X` | 15m | 2020-01-01 to 2025-12-31 (6.0 yrs) | ❌ REJECTED | 35 | 25.71% | 0.66 | -1.99% | -3.18% | 4.22% | -0.19 | 2.27 |
| **Session Liquidity Sweep + MSS + FVG Limit (GBPUSD 30m)** | `GBPUSD=X` | 30m | 2020-01-01 to 2025-12-31 (6.0 yrs) | ❌ REJECTED | 15 | 53.33% | 4.06 | 3.84% | 0.52% | 1.46% | 0.48 | 2.41 |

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
