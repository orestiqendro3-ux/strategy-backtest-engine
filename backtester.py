import json
import math
from datetime import datetime, timezone
from pathlib import Path
import numpy as np
import pandas as pd
import yfinance as yf
from backtesting import Backtest, Strategy
from backtesting.lib import crossover


def fetch_ohlcv(symbol: str, timeframe: str = "1h", period: str = "2y") -> pd.DataFrame:
    """Fetches clean OHLCV data from yfinance formatted for Backtesting.py."""
    df = yf.download(tickers=symbol, interval=timeframe, period=period, progress=False, auto_adjust=True)
    if df.empty:
        raise ValueError(f"No data returned for {symbol} on {timeframe} timeframe.")

    if isinstance(df.columns, pd.MultiIndex):
        df.columns = df.columns.get_level_values(0)

    df = df[["Open", "High", "Low", "Close", "Volume"]].dropna()
    df["Volume"] = df["Volume"].replace(0, 1)
    return df


def run_strategy_backtest(
    strategy_cls: type[Strategy],
    strategy_meta: dict,
    df: pd.DataFrame,
    initial_cash: float = 10000.0,
    commission: float = 0.0005,
    min_trades: int = 100,
) -> dict:
    """
    Splits data 70/30 (In-Sample / Out-of-Sample), runs Backtesting.py,
    validates against overfitting guardrails, and returns EdgeDesk JSON schema.
    """
    split_idx = int(len(df) * 0.70)
    is_df = df.iloc[:split_idx]
    oos_df = df.iloc[split_idx:]

    bt_is = Backtest(is_df, strategy_cls, cash=initial_cash, commission=commission, exclusive_orders=True)
    stats_is = bt_is.run()

    bt_oos = Backtest(oos_df, strategy_cls, cash=initial_cash, commission=commission, exclusive_orders=True)
    stats_oos = bt_oos.run()

    bt_full = Backtest(df, strategy_cls, cash=initial_cash, commission=commission, exclusive_orders=True)
    stats_full = bt_full.run()

    def clean_num(val, default=0.0):
        if val is None or (isinstance(val, float) and (math.isnan(val) or math.isinf(val))):
            return default
        return round(float(val), 2)

    total_trades = int(stats_full["# Trades"])
    is_return = clean_num(stats_is["Return [%]"])
    oos_return = clean_num(stats_oos["Return [%]"])
    net_return = clean_num(stats_full["Return [%]"])
    win_rate = clean_num(stats_full["Win Rate [%]"])
    profit_factor = clean_num(stats_full["Profit Factor"])
    max_drawdown = abs(clean_num(stats_full["Max. Drawdown [%]"]))
    sharpe = clean_num(stats_full["Sharpe Ratio"])

    trades_df = stats_full["_trades"]
    avg_rr = 0.0
    if not trades_df.empty:
        wins = trades_df[trades_df["PnL"] > 0]["PnL"]
        losses = trades_df[trades_df["PnL"] < 0]["PnL"]
        if len(wins) > 0 and len(losses) > 0:
            avg_rr = round(float(wins.mean() / abs(losses.mean())), 2)

    is_valid = (total_trades >= min_trades) and (oos_return > 0)
    status = "validated" if is_valid else "rejected"

    eq_series = stats_full["_equity_curve"]["Equity"]
    step = max(1, len(eq_series) // 150)
    sampled_eq = eq_series.iloc[::step]
    equity_curve = [
        {"date": idx.strftime("%Y-%m-%d"), "balance": round(float(val), 2)}
        for idx, val in sampled_eq.items()
    ]

    return {
        "id": strategy_meta["id"],
        "name": strategy_meta["name"],
        "source_url": strategy_meta.get("source_url", ""),
        "asset": strategy_meta["asset"],
        "timeframe": strategy_meta["timeframe"],
        "status": status,
        "rules": strategy_meta["rules"],
        "metrics": {
            "total_trades": total_trades,
            "win_rate_pct": win_rate,
            "profit_factor": profit_factor,
            "net_return_pct": net_return,
            "max_drawdown_pct": max_drawdown,
            "sharpe_ratio": sharpe,
            "avg_rr": avg_rr,
            "in_sample_return_pct": is_return,
            "out_of_sample_return_pct": oos_return,
        },
        "equity_curve": equity_curve,
    }


def save_strategy_result(result: dict, output_path: str = "data/strategies.json") -> None:
    """Upserts a strategy result into data/strategies.json matching EdgeDesk's contract."""
    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)

    if path.exists():
        with open(path, "r", encoding="utf-8") as f:
            payload = json.load(f)
    else:
        payload = {"last_updated": "", "strategies": []}

    existing_idx = next(
        (i for i, s in enumerate(payload["strategies"]) if s["id"] == result["id"]),
        None,
    )
    if existing_idx is not None:
        payload["strategies"][existing_idx] = result
    else:
        payload["strategies"].append(result)

    payload["last_updated"] = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    with open(path, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2)

    print(f"[Saved] {result['name']} ({result['status'].upper()}) -> {output_path}")


def compute_rsi(close: pd.Series, period: int = 14) -> pd.Series:
    delta = close.diff()
    gain = delta.clip(lower=0).ewm(alpha=1 / period, adjust=False).mean()
    loss = (-delta.clip(upper=0)).ewm(alpha=1 / period, adjust=False).mean()
    rs = gain / loss.replace(0, np.nan)
    return 100 - (100 / (1 + rs))


def compute_ema(close: pd.Series, period: int = 200) -> pd.Series:
    return close.ewm(span=period, adjust=False).mean()


class SampleRsiMeanReversion(Strategy):
    rsi_period = 14
    ema_period = 200
    rsi_buy = 30
    rsi_sell = 70

    def init(self):
        self.rsi = self.I(compute_rsi, pd.Series(self.data.Close), self.rsi_period)
        self.ema = self.I(compute_ema, pd.Series(self.data.Close), self.ema_period)

    def next(self):
        price = self.data.Close[-1]
        if not self.position:
            if price > self.ema[-1] and crossover(self.rsi, self.rsi_buy):
                self.buy()
        elif crossover(self.rsi, self.rsi_sell) or price < self.ema[-1]:
            self.position.close()


if __name__ == "__main__":
    sample_meta = {
        "id": "rsi-mean-reversion-1h",
        "name": "RSI Mean Reversion + 200 EMA",
        "source_url": "https://example.com",
        "asset": "EURUSD=X",
        "timeframe": "1h",
        "rules": {
            "indicators": ["RSI(14)", "EMA(200)"],
            "entry": "Buy when price is above 200 EMA and 14-period RSI crosses above 30.",
            "exit": "Close trade when RSI crosses above 70 or price closes below 200 EMA.",
            "stop_loss": "Dynamic exit on 200 EMA breakdown",
            "take_profit": "RSI > 70 overbought exit",
        },
    }

    print("Fetching historical data...")
    df_eurusd = fetch_ohlcv(symbol=sample_meta["asset"], timeframe=sample_meta["timeframe"], period="2y")

    print("Running deterministic backtest (70% IS / 30% OOS)...")
    backtest_output = run_strategy_backtest(SampleRsiMeanReversion, sample_meta, df_eurusd)
    save_strategy_result(backtest_output)
