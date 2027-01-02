# Backtest Results
**Last Updated:** `2027-01-02T14:23:38Z`

## Summary Table
| Strategy | Asset | TF | Time Span | Status | Trades | Win Rate | Profit Factor | Net Return | OOS Return | Max DD | Sharpe | Avg R:R |
| :--- | :--- | :--- | :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Session Liquidity Sweep + MSS + FVG (EURUSD 15m)** | `EURUSD=X` | 15m | 2020-01-01 to 2025-12-31 (6.0 yrs) | ❌ REJECTED | 442 | 34.16% | 0.77 | -21.21% | -4.73% | 25.49% | -0.71 | 1.51 |
| **Session Liquidity Sweep + MSS + FVG (EURUSD 30m)** | `EURUSD=X` | 30m | 2020-01-01 to 2025-12-31 (6.0 yrs) | ❌ REJECTED | 250 | 40.4% | 1.17 | 8.7% | 2.01% | 11.96% | 0.31 | 1.71 |
| **Session Liquidity Sweep + MSS + FVG (GBPUSD 15m)** | `GBPUSD=X` | 15m | 2020-01-01 to 2025-12-31 (6.0 yrs) | ❌ REJECTED | 407 | 33.91% | 0.78 | -18.88% | -7.39% | 21.38% | -0.64 | 1.56 |
| **Session Liquidity Sweep + MSS + FVG (GBPUSD 30m)** | `GBPUSD=X` | 30m | 2020-01-01 to 2025-12-31 (6.0 yrs) | ❌ REJECTED | 257 | 34.24% | 0.73 | -15.17% | -4.96% | 17.14% | -0.75 | 1.41 |

## Strategy Rules & Details
### Session Liquidity Sweep + MSS + FVG (EURUSD 15m) (`EURUSD=X` · 15m)
- **Status:** `REJECTED`
- **Time Span:** 2020-01-01 to 2025-12-31 (6.0 yrs)
- **Indicators:** 1H Swing Bias, Session Liquidity (PDL/Asia/London), 15m Internal MSS, 15m FVG
- **Entry:** Mon-Thu London (02:00-05:00 NY) or NY (08:00-11:30 NY) sweep of untaken PDL/Asia/London liquidity (PDH/PDL allowed counter-1H bias); 15m MSS within 180 mins + FVG confirmation close entry.
- **Exit:** Net 2.0R Take Profit (commission-adjusted & locked to actual fill price) or sweep extreme +/- spread Stop Loss.
- **Stop Loss:** Below/above sweep extreme +/- spread buffer (min 7 pips, max 64 pips)
- **Take Profit:** Fixed Net 2.0R (commission-compensated)

### Session Liquidity Sweep + MSS + FVG (EURUSD 30m) (`EURUSD=X` · 30m)
- **Status:** `REJECTED`
- **Time Span:** 2020-01-01 to 2025-12-31 (6.0 yrs)
- **Indicators:** 1H Swing Bias, Session Liquidity (PDL/Asia/London), 30m Internal MSS, 30m FVG
- **Entry:** Mon-Thu London (02:00-05:00 NY) or NY (08:00-11:30 NY) sweep of untaken PDL/Asia/London liquidity (PDH/PDL allowed counter-1H bias); 30m MSS within 180 mins + FVG confirmation close entry.
- **Exit:** Net 2.0R Take Profit (commission-adjusted & locked to actual fill price) or sweep extreme +/- spread Stop Loss.
- **Stop Loss:** Below/above sweep extreme +/- spread buffer (min 7 pips, max 64 pips)
- **Take Profit:** Fixed Net 2.0R (commission-compensated)

### Session Liquidity Sweep + MSS + FVG (GBPUSD 15m) (`GBPUSD=X` · 15m)
- **Status:** `REJECTED`
- **Time Span:** 2020-01-01 to 2025-12-31 (6.0 yrs)
- **Indicators:** 1H Swing Bias, Session Liquidity (PDL/Asia/London), 15m Internal MSS, 15m FVG
- **Entry:** Mon-Thu London (02:00-05:00 NY) or NY (08:00-11:30 NY) sweep of untaken PDL/Asia/London liquidity (PDH/PDL allowed counter-1H bias); 15m MSS within 180 mins + FVG confirmation close entry.
- **Exit:** Net 2.0R Take Profit (commission-adjusted & locked to actual fill price) or sweep extreme +/- spread Stop Loss.
- **Stop Loss:** Below/above sweep extreme +/- spread buffer (min 8 pips, max 72 pips)
- **Take Profit:** Fixed Net 2.0R (commission-compensated)

### Session Liquidity Sweep + MSS + FVG (GBPUSD 30m) (`GBPUSD=X` · 30m)
- **Status:** `REJECTED`
- **Time Span:** 2020-01-01 to 2025-12-31 (6.0 yrs)
- **Indicators:** 1H Swing Bias, Session Liquidity (PDL/Asia/London), 30m Internal MSS, 30m FVG
- **Entry:** Mon-Thu London (02:00-05:00 NY) or NY (08:00-11:30 NY) sweep of untaken PDL/Asia/London liquidity (PDH/PDL allowed counter-1H bias); 30m MSS within 180 mins + FVG confirmation close entry.
- **Exit:** Net 2.0R Take Profit (commission-adjusted & locked to actual fill price) or sweep extreme +/- spread Stop Loss.
- **Stop Loss:** Below/above sweep extreme +/- spread buffer (min 8 pips, max 72 pips)
- **Take Profit:** Fixed Net 2.0R (commission-compensated)
