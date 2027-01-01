# Backtest Results
**Last Updated:** `2027-01-01T18:14:27Z`

## Summary Table
| Strategy | Asset | TF | Time Span | Status | Trades | Win Rate | Profit Factor | Net Return | OOS Return | Max DD | Sharpe | Avg R:R |
| :--- | :--- | :--- | :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **NY Session Liquidity Sweep + MSS + FVG (EURUSD)** | `EURUSD=X` | 5m | 2020-01-01 to 2025-12-31 (6.0 yrs) | ❌ REJECTED | 762 | 36.48% | 0.95 | -8.62% | 3.47% | 17.03% | -0.34 | 1.62 |
| **NY Session Liquidity Sweep + MSS + FVG (GBPUSD)** | `GBPUSD=X` | 5m | 2020-01-01 to 2025-12-31 (6.0 yrs) | ❌ REJECTED | 766 | 33.03% | 0.86 | -22.76% | -5.25% | 23.62% | -1.01 | 1.65 |

## Strategy Rules & Details
### NY Session Liquidity Sweep + MSS + FVG (EURUSD) (`EURUSD=X` · 5m)
- **Status:** `REJECTED`
- **Time Span:** 2020-01-01 to 2025-12-31 (6.0 yrs)
- **Indicators:** 1H Swing Bias, Session Liquidity (PDL/Asia/London), 5m Internal MSS, 5m FVG
- **Entry:** Sweep of untaken PDL/Asia/London level during London (02:00-05:00 NY) or NY (08:00-11:30 NY) killzone aligned with 1H bias; 5m MSS within 18 bars + 5m FVG confirmation.
- **Exit:** Fixed 2.0R Take Profit (locked to actual fill price), sweep extreme +/- spread Stop Loss, or Friday 16:00 NY weekend close.
- **Stop Loss:** Below/above sweep extreme +/- spread buffer (min 10 pips, max 40 pips)
- **Take Profit:** Fixed 2.0R (2.0x actual stop distance)

### NY Session Liquidity Sweep + MSS + FVG (GBPUSD) (`GBPUSD=X` · 5m)
- **Status:** `REJECTED`
- **Time Span:** 2020-01-01 to 2025-12-31 (6.0 yrs)
- **Indicators:** 1H Swing Bias, Session Liquidity (PDL/Asia/London), 5m Internal MSS, 5m FVG
- **Entry:** Sweep of untaken PDL/Asia/London level during London (02:00-05:00 NY) or NY (08:00-11:30 NY) killzone aligned with 1H bias; 5m MSS within 18 bars + 5m FVG confirmation.
- **Exit:** Fixed 2.0R Take Profit (locked to actual fill price), sweep extreme +/- spread Stop Loss, or Friday 16:00 NY weekend close.
- **Stop Loss:** Below/above sweep extreme +/- spread buffer (min 12 pips, max 45 pips)
- **Take Profit:** Fixed 2.0R (2.0x actual stop distance)
