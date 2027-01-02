# Backtest Results
**Last Updated:** `2027-01-02T14:44:19Z`

## Summary Table
| Strategy | Asset | TF | Time Span | Status | Trades | Win Rate | Profit Factor | Net Return | OOS Return | Max DD | Sharpe | Avg R:R |
| :--- | :--- | :--- | :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Prop Firm Intraday Liquidity Sweep + MSS + FVG (EURUSD 30m)** | `EURUSD=X` | 30m | 2020-01-01 to 2025-12-31 (6.0 yrs) | ❌ REJECTED | 294 | 46.6% | 1.21 | 13.96% | 2.83% | 5.63% | 0.54 | 1.44 |
| **Prop Firm Multi-Day Liquidity Sweep + MSS + FVG (EURUSD 30m)** | `EURUSD=X` | 30m | 2020-01-01 to 2025-12-31 (6.0 yrs) | ❌ REJECTED | 81 | 38.27% | 1.02 | -1.9% | 5.28% | 7.51% | -0.08 | 1.51 |
| **Prop Firm Intraday Liquidity Sweep + MSS + FVG (GBPUSD 30m)** | `GBPUSD=X` | 30m | 2020-01-01 to 2025-12-31 (6.0 yrs) | ❌ REJECTED | 123 | 39.02% | 0.82 | -3.76% | -1.47% | 7.54% | -0.33 | 1.28 |

## Strategy Rules & Details
### Prop Firm Intraday Liquidity Sweep + MSS + FVG (EURUSD 30m) (`EURUSD=X` · 30m)
- **Status:** `REJECTED`
- **Time Span:** 2020-01-01 to 2025-12-31 (6.0 yrs)
- **Indicators:** 1H Swing Bias, Session Liquidity (PDL/Asia/London), 30m Internal MSS, 30m FVG, Prop Risk Guard
- **Entry:** Mon-Thu London (02:00-05:00 NY) or NY (08:00-11:30 NY) liquidity sweep + 30m MSS (180m window) + FVG close; 0.50% risk (halved to 0.25% above 3.5% DD).
- **Exit:** Net 2.0R+ Take Profit, sweep extreme +/- spread Stop Loss, 15m pre-news flatten, or 16:00 NY daily EOD close.
- **Stop Loss:** Below/above sweep extreme +/- spread buffer (max 2.0% daily loss circuit breaker)
- **Take Profit:** Fixed Net 2.0R+ (commission & EOD-compensated)

### Prop Firm Multi-Day Liquidity Sweep + MSS + FVG (EURUSD 30m) (`EURUSD=X` · 30m)
- **Status:** `REJECTED`
- **Time Span:** 2020-01-01 to 2025-12-31 (6.0 yrs)
- **Indicators:** 1H Swing Bias, Session Liquidity (PDL/Asia/London), 30m Internal MSS, 30m FVG, Prop Risk Guard
- **Entry:** Mon-Thu London/NY liquidity sweep + 30m MSS + FVG close; 0.50% risk (halved to 0.25% above 3.5% DD); overnight hold allowed (Mon-Thu).
- **Exit:** Net 2.0R+ Take Profit, sweep extreme +/- spread Stop Loss, 15m pre-news flatten, or Friday 16:00 NY weekend close.
- **Stop Loss:** Below/above sweep extreme +/- spread buffer (max 2.0% daily loss circuit breaker)
- **Take Profit:** Fixed Net 2.0R+ (commission-compensated)

### Prop Firm Intraday Liquidity Sweep + MSS + FVG (GBPUSD 30m) (`GBPUSD=X` · 30m)
- **Status:** `REJECTED`
- **Time Span:** 2020-01-01 to 2025-12-31 (6.0 yrs)
- **Indicators:** 1H Swing Bias, Session Liquidity (PDL/Asia/London), 30m Internal MSS, 30m FVG, Prop Risk Guard
- **Entry:** Mon-Thu London/NY liquidity sweep + 30m MSS + FVG close; 0.50% risk (halved to 0.25% above 3.5% DD).
- **Exit:** Net 2.0R+ Take Profit, sweep extreme +/- spread Stop Loss, 15m pre-news flatten, or 16:00 NY daily EOD close.
- **Stop Loss:** Below/above sweep extreme +/- spread buffer (max 2.0% daily loss circuit breaker)
- **Take Profit:** Fixed Net 2.0R+ (commission & EOD-compensated)
