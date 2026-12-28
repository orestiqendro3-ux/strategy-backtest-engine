from backtesting import Strategy
from backtesting.lib import crossover
import pandas as pd
import ta


class EmaCrossover(Strategy):
    """Sample Strategy 1: Simple 20/50 EMA Trend Crossover"""
    n1 = 20
    n2 = 50

    def init(self):
        close = pd.Series(self.data.Close)
        self.ema1 = self.I(ta.trend.ema_indicator, close, self.n1)
        self.ema2 = self.I(ta.trend.ema_indicator, close, self.n2)

    def next(self):
        if crossover(self.ema1, self.ema2):
            self.position.close()
            self.buy()
        elif crossover(self.ema2, self.ema1):
            self.position.close()
            self.sell()


class RsiMeanReversion(Strategy):
    """Sample Strategy 2: Oversold/Overbought RSI Reversal"""
    rsi_period = 14
    oversold = 30
    overbought = 70

    def init(self):
        close = pd.Series(self.data.Close)
        self.rsi = self.I(ta.momentum.rsi, close, self.rsi_period)

    def next(self):
        if self.rsi[-1] < self.oversold and not self.position:
            self.buy()
        elif self.rsi[-1] > self.overbought and self.position:
            self.position.close()


# Register every strategy you want the automated backtester to run here:
STRATEGIES = [
    {
        "name": "EMA 20/50 Crossover",
        "class": EmaCrossover,
        "symbol": "EURUSD=X",
        "timeframe": "1h",
        "period": "730d",  # Max history for 1h data on yfinance
    },
    {
        "name": "RSI 14 Mean Reversion",
        "class": RsiMeanReversion,
        "symbol": "BTC-USD",
        "timeframe": "1h",
        "period": "730d",
    },
]
