# Backtest Results
**Last Updated:** `2026-12-29T13:25:23Z`

## Summary Table
| Strategy | Asset | TF | Status | Trades | Win Rate | Profit Factor | Net Return | OOS Return | Max DD | Sharpe | Avg R:R |
| :--- | :--- | :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **RSI Mean Reversion + 200 EMA** | `EURUSD=X` | 1h | ❌ REJECTED | 48 | 18.75% | 0.46 | -6.49% | -3.3% | 7.11% | -0.75 | 1.99 |
| **EMA 20/50 Trend Crossover** | `BTC-USD` | 1h | ❌ REJECTED | 0 | 0.0% | 0.0 | 0.0% | 0.0% | 0.0% | 0.0 | 0.0 |

## Strategy Rules & Details
### RSI Mean Reversion + 200 EMA (`EURUSD=X` · 1h)
- **Status:** `REJECTED`
- **Indicators:** RSI(14), EMA(200)
- **Entry:** Buy when price is above 200 EMA and 14-period RSI crosses above 30.
- **Exit:** Close trade when RSI crosses above 70 or price closes below 200 EMA.
- **Stop Loss:** Dynamic exit on 200 EMA breakdown
- **Take Profit:** RSI > 70 overbought exit

### EMA 20/50 Trend Crossover (`BTC-USD` · 1h)
- **Status:** `REJECTED`
- **Indicators:** EMA(20), EMA(50)
- **Entry:** Go long when 20 EMA crosses above 50 EMA; go short on downward crossover.
- **Exit:** Reverse position on opposite EMA crossover.
- **Stop Loss:** Opposite crossover signal
- **Take Profit:** Trend ride until crossover reversal
