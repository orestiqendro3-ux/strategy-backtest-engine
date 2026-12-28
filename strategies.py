import pandas as pd
from backtesting import Strategy
from backtesting.lib import crossover
from backtester import compute_ema, compute_rsi


class RsiMeanReversionEma(Strategy):
    """Strategy 1: 14-period RSI Mean Reversion filtered by 200 EMA"""
    rsi_period = 14
    ema_period = 200
    rsi_buy = 30
    rsi_sell = 70

    def init(self):
        close = pd.Series(self.data.Close)
        self.rsi = self.I(compute_rsi, close, self.rsi_period)
        self.ema = self.I(compute_ema, close, self.ema_period)

    def next(self):
        price = self.data.Close[-1]
        if not self.position:
            if price > self.ema[-1] and crossover(self.rsi, self.rsi_buy):
                self.buy()
        elif crossover(self.rsi, self.rsi_sell) or price < self.ema[-1]:
            self.position.close()


class EmaTrendCrossover(Strategy):
    """Strategy 2: 20/50 EMA Trend Crossover"""
    fast_ema = 20
    slow_ema = 50

    def init(self):
        close = pd.Series(self.data.Close)
        self.ema_fast = self.I(compute_ema, close, self.fast_ema)
        self.ema_slow = self.I(compute_ema, close, self.slow_ema)

    def next(self):
        if crossover(self.ema_fast, self.ema_slow):
            if self.position.is_short:
                self.position.close()
            if not self.position:
                self.buy()
        elif crossover(self.ema_slow, self.ema_fast):
            if self.position.is_long:
                self.position.close()
            if not self.position:
                self.sell()


# Add every strategy you want to test to this list:
STRATEGIES = [
    {
        "class": RsiMeanReversionEma,
        "period": "2y",
        "meta": {
            "id": "rsi-mean-reversion-ema200-1h",
            "name": "RSI Mean Reversion + 200 EMA",
            "source_url": "https://investopedia.com",
            "asset": "EURUSD=X",
            "timeframe": "1h",
            "rules": {
                "indicators": ["RSI(14)", "EMA(200)"],
                "entry": "Buy when price is above 200 EMA and 14-period RSI crosses above 30.",
                "exit": "Close trade when RSI crosses above 70 or price closes below 200 EMA.",
                "stop_loss": "Dynamic exit on 200 EMA breakdown",
                "take_profit": "RSI > 70 overbought exit",
            },
        },
    },
    {
        "class": EmaTrendCrossover,
        "period": "2y",
        "meta": {
            "id": "ema-20-50-crossover-1h",
            "name": "EMA 20/50 Trend Crossover",
            "source_url": "https://investopedia.com",
            "asset": "BTC-USD",
            "timeframe": "1h",
            "rules": {
                "indicators": ["EMA(20)", "EMA(50)"],
                "entry": "Go long when 20 EMA crosses above 50 EMA; go short on downward crossover.",
                "exit": "Reverse position on opposite EMA crossover.",
                "stop_loss": "Opposite crossover signal",
                "take_profit": "Trend ride until crossover reversal",
            },
        },
    },
]
