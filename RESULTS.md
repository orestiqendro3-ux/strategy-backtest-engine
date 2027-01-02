# Backtest Results
**Last Updated:** `2027-01-02T13:06:49Z`

## Summary Table
| Strategy | Asset | TF | Time Span | Status | Trades | Win Rate | Profit Factor | Net Return | OOS Return | Max DD | Sharpe | Avg R:R |
| :--- | :--- | :--- | :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Session Liquidity Sweep + MSS + FVG Limit (EURUSD 15m)** | `EURUSD=X` | 15m | 2020-01-01 to 2025-12-31 (6.0 yrs) | ❌ REJECTED | 281 | 30.96% | 0.61 | -24.21% | -1.12% | 27.44% | -1.16 | 1.37 |
| **Session Liquidity Sweep + MSS + FVG Limit (EURUSD 30m)** | `EURUSD=X` | 30m | 2020-01-01 to 2025-12-31 (6.0 yrs) | ❌ REJECTED | 171 | 38.6% | 0.85 | -5.72% | -2.93% | 8.97% | -0.3 | 1.34 |
| **Session Liquidity Sweep + MSS + FVG Limit (GBPUSD 15m)** | `GBPUSD=X` | 15m | 2020-01-01 to 2025-12-31 (6.0 yrs) | ❌ REJECTED | 270 | 32.22% | 0.85 | -16.26% | -1.65% | 20.05% | -0.58 | 1.59 |
| **Session Liquidity Sweep + MSS + FVG Limit (GBPUSD 30m)** | `GBPUSD=X` | 30m | 2020-01-01 to 2025-12-31 (6.0 yrs) | ❌ REJECTED | 168 | 36.9% | 0.81 | -9.68% | -3.31% | 15.87% | -0.4 | 1.35 |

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
