# Backtest Results
**Last Updated:** `2026-12-30T09:56:16Z`

## Summary Table
| Strategy | Asset | TF | Time Span | Status | Trades | Win Rate | Profit Factor | Net Return | OOS Return | Max DD | Sharpe | Avg R:R |
| :--- | :--- | :--- | :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **RSI Mean Reversion + 200 EMA** | `EURUSD=X` | 1h | N/A | ❌ REJECTED | 48 | 18.75% | 0.78 | -60.89% | -44.83% | 70.2% | -0.42 | 3.03 |
| **EMA 20/50 Trend Crossover** | `BTC-USD` | 1h | N/A | ❌ REJECTED | 4 | 25.0% | 0.26 | -89.69% | -85.89% | 92.18% | -0.47 | 0.41 |
| **NY Session Liquidity Sweep + MSS + FVG (1H/5m)** | `EURUSD=X` | 5m | 2020-01-01 to 2025-12-31 (6.0 yrs) | ❌ REJECTED | 17 | 41.18% | 0.39 | -15.15% | -9.81% | 19.88% | -0.46 | 0.48 |

## Strategy Rules & Details
### RSI Mean Reversion + 200 EMA (`EURUSD=X` · 1h)
- **Status:** `REJECTED`
- **Time Span:** N/A
- **Indicators:** RSI(14), EMA(200)
- **Entry:** Buy when price is above 200 EMA and 14-period RSI crosses above 30.
- **Exit:** Close trade when RSI crosses above 70 or price closes below 200 EMA.
- **Stop Loss:** Dynamic exit on 200 EMA breakdown
- **Take Profit:** RSI > 70 overbought exit

### EMA 20/50 Trend Crossover (`BTC-USD` · 1h)
- **Status:** `REJECTED`
- **Time Span:** N/A
- **Indicators:** EMA(20), EMA(50)
- **Entry:** Go long when 20 EMA crosses above 50 EMA; go short on downward crossover.
- **Exit:** Reverse position on opposite EMA crossover.
- **Stop Loss:** Opposite crossover signal
- **Take Profit:** Trend ride until crossover reversal

### NY Session Liquidity Sweep + MSS + FVG (1H/5m) (`EURUSD=X` · 5m)
- **Status:** `REJECTED`
- **Time Span:** 2020-01-01 to 2025-12-31 (6.0 yrs)
- **Indicators:** 1H Fractal Swing Bias, Session Liquidity (PDL/Asia/London), 5m FVG
- **Entry:** 1H bias aligned; sweep of untaken PDL/Asia/London level between 08:30-11:00 NY; 5m MSS within 6 bars; buy/sell limit at lowest/highest FVG.
- **Exit:** 2R Take Profit, sweep extreme +/- spread Stop Loss, or forced close at 16:00 NY.
- **Stop Loss:** Below/above sweep extreme + spread buffer
- **Take Profit:** 2R (twice stop distance)
