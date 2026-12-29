import glob
import json
import math
from datetime import datetime, time, timezone
from pathlib import Path
import numpy as np
import pandas as pd
import yfinance as yf
from backtesting import Backtest, Strategy


def fetch_ohlcv(symbol: str, timeframe: str = "5m", period: str = "60d") -> pd.DataFrame:
    """
    Loads local HistData Generic ASCII files (CSV or ZIP), converts EST (UTC-5)
    to America/New_York time, resamples to the requested timeframe, and falls back
    to yfinance if no local files match.
    """
    clean_symbol = symbol.replace("=X", "").replace("/", "").replace("-", "").upper()
    patterns = [
        f"data/DAT_ASCII_{clean_symbol}_*.csv",
        f"data/DAT_ASCII_{clean_symbol}_*.zip",
        f"DAT_ASCII_{clean_symbol}_*.csv",
        f"DAT_ASCII_{clean_symbol}_*.zip",
    ]
    files = sorted({f for pattern in patterns for f in glob.glob(pattern)})

    if files:
        print(f"[Data] Loading {len(files)} local HistData file(s) for {clean_symbol}...")
        dfs = [
            pd.read_csv(
                f,
                sep=";",
                names=["Datetime", "Open", "High", "Low", "Close", "Volume"],
            )
            for f in files
        ]
        df = pd.concat(dfs, ignore_index=True)
        df["Datetime"] = pd.to_datetime(df["Datetime"], format="%Y%m%d %H%M%S")
        df.set_index("Datetime", inplace=True)
        df.sort_index(inplace=True)
        df = df[~df.index.duplicated(keep="first")]

        # HistData ASCII is fixed UTC-5 (Etc/GMT+5); convert to America/New_York (handles DST)
        df.index = df.index.tz_localize("Etc/GMT+5").tz_convert("America/New_York").tz_localize(None)

        df["Volume"] = df["Volume"].replace(0, 1)

        tf_map = {
            "1m": "1min",
            "5m": "5min",
            "15m": "15min",
            "30m": "30min",
            "1h": "1h",
            "4h": "4h",
            "1d": "1D",
        }
        pandas_tf = tf_map.get(timeframe.lower(), timeframe)

        if pandas_tf != "1min":
            df = (
                df.resample(pandas_tf)
                .agg(
                    {
                        "Open": "first",
                        "High": "max",
                        "Low": "min",
                        "Close": "last",
                        "Volume": "sum",
                    }
                )
                .dropna()
            )
            df["Volume"] = df["Volume"].replace(0, 1)

        return df[["Open", "High", "Low", "Close", "Volume"]]

    print(f"[Data] No local HistData found for {clean_symbol}, falling back to yfinance...")
    df = yf.download(tickers=symbol, interval=timeframe, period=period, progress=False, auto_adjust=True)
    if df.empty:
        raise ValueError(f"No data returned for {symbol} on {timeframe} timeframe.")
    if isinstance(df.columns, pd.MultiIndex):
        df.columns = df.columns.get_level_values(0)
    df = df[["Open", "High", "Low", "Close", "Volume"]].dropna()
    df["Volume"] = df["Volume"].replace(0, 1)
    return df


def compute_1h_bias_series(df_5m: pd.DataFrame) -> pd.Series:
    """
    Resamples 5m data to 1H, tracks confirmed 5-bar fractal swing highs/lows,
    and returns +1 (bullish bias), -1 (bearish bias), or 0 aligned to 5m bars
    without lookahead bias.
    """
    df_1h = (
        df_5m.resample("1h")
        .agg({"Open": "first", "High": "max", "Low": "min", "Close": "last"})
        .dropna()
    )

    highs = df_1h["High"].values
    lows = df_1h["Low"].values
    closes = df_1h["Close"].values
    n = len(df_1h)

    bias_1h = np.zeros(n, dtype=int)
    last_swing_high = np.nan
    last_swing_low = np.nan
    current_bias = 0

    for i in range(n):
        # Confirm 5-bar fractal at i-2 once bar i closes (2 candles on each side)
        if i >= 4:
            p = i - 2
            if (
                highs[p] > highs[p - 1]
                and highs[p] > highs[p - 2]
                and highs[p] > highs[p + 1]
                and highs[p] > highs[p + 2]
            ):
                last_swing_high = highs[p]
            if (
                lows[p] < lows[p - 1]
                and lows[p] < lows[p - 2]
                and lows[p] < lows[p + 1]
                and lows[p] < lows[p + 2]
            ):
                last_swing_low = lows[p]

        # Check if 1H close breaks the latest confirmed swing point
        broke_high = not np.isnan(last_swing_high) and closes[i] > last_swing_high
        broke_low = not np.isnan(last_swing_low) and closes[i] < last_swing_low

        if broke_high and not broke_low:
            current_bias = 1
            last_swing_high = np.nan  # Require a new swing high for subsequent breaks
        elif broke_low and not broke_high:
            current_bias = -1
            last_swing_low = np.nan

        bias_1h[i] = current_bias

    # Shift by 1H so 5m bars inside hour H only see the bias from completed hour H-1
    s_1h = pd.Series(bias_1h, index=df_1h.index).shift(1).fillna(0)
    return s_1h.reindex(df_5m.index, method="ffill").fillna(0).astype(int)


class SessionSweepFvgStrategy(Strategy):
    """
    NY Session Liquidity Sweep + MSS + FVG Limit Strategy (Long & Short symmetric).
    Requires 5m OHLCV data indexed in America/New_York time.
    """
    risk_pct = 0.01          # 1% account risk per trade
    rr_ratio = 2.0           # 2R target
    spread_buffer = 0.00015  # 1.5 pips buffer for spread (adjust for JPY/Gold)
    mss_window_bars = 6      # Structure shift must occur within 6 candles of sweep
    news_timestamps = ()     # Optional tuple of NY datetime strings e.g. ("2024-05-03 08:30:00",)

    def init(self):
        df = self.data.df
        self.bias_1h = self.I(lambda: compute_1h_bias_series(df).values, name="Bias1H")
        self.news_times = pd.to_datetime(list(self.news_timestamps))

        # Session & daily tracking state
        self.current_ny_date = None
        self.prev_day_low = np.nan
        self.prev_day_high = np.nan
        self.running_day_low = np.nan
        self.running_day_high = np.nan

        self.asia_low = np.nan
        self.asia_high = np.nan
        self.london_low = np.nan
        self.london_high = np.nan

        # Flags ensuring each level is only swept once
        self.pdl_taken = False
        self.pdh_taken = False
        self.asia_low_taken = False
        self.asia_high_taken = False
        self.london_low_taken = False
        self.london_high_taken = False

        # Confirmed 5m fractal swings
        self.last_5m_swing_high = np.nan
        self.last_5m_swing_low = np.nan

        # Daily trade & setup state
        self.traded_today = False
        self.active_setup = None  # Holds sweep, MSS, and FVG state

    def _is_news_blackout(self, ts: pd.Timestamp) -> bool:
        if len(self.news_times) == 0:
            return False
        diffs = np.abs((self.news_times - ts).total_seconds())
        return bool(np.any(diffs <= 900))  # +/- 15 minutes (900 seconds)

    def _cancel_all_orders(self):
        for order in list(self.orders):
            order.cancel()

    def _update_5m_swings(self):
        if len(self.data) < 5:
            return
        # Pivot is at index -3 (2 closed candles to its right: -2 and -1)
        h = self.data.High
        l = self.data.Low
        if h[-3] > h[-4] and h[-3] > h[-5] and h[-3] > h[-2] and h[-3] > h[-1]:
            self.last_5m_swing_high = h[-3]
        if l[-3] < l[-4] and l[-3] < l[-5] and l[-3] < l[-2] and l[-3] < l[-1]:
            self.last_5m_swing_low = l[-3]

    def next(self):
        ts = self.data.index[-1]
        t = ts.time()
        ny_date = ts.date()

        # 1. Rollover daily levels at midnight NY time
        if self.current_ny_date != ny_date:
            if self.current_ny_date is not None:
                self.prev_day_low = self.running_day_low
                self.prev_day_high = self.running_day_high
            self.current_ny_date = ny_date
            self.running_day_low = self.data.Low[-1]
            self.running_day_high = self.data.High[-1]

            self.asia_low = np.nan
            self.asia_high = np.nan
            self.london_low = np.nan
            self.london_high = np.nan

            self.pdl_taken = False
            self.pdh_taken = False
            self.asia_low_taken = False
            self.asia_high_taken = False
            self.london_low_taken = False
            self.london_high_taken = False

            self.traded_today = False
            self.active_setup = None
        else:
            self.running_day_low = min(self.running_day_low, self.data.Low[-1])
            self.running_day_high = max(self.running_day_high, self.data.High[-1])

        # Update confirmed 5m fractal swings
        self._update_5m_swings()

        # 2. Build Asian (20:00-00:00) and London (02:00-05:00) session ranges
        # Note: Asian session starts at 20:00 on the prior evening for the upcoming NY session
        if t >= time(20, 0):
            # Reset for next day's NY session when 20:00 begins
            if t == time(20, 0):
                self.asia_low = self.data.Low[-1]
                self.asia_high = self.data.High[-1]
                self.asia_low_taken = False
                self.asia_high_taken = False
            else:
                self.asia_low = np.nanmin([self.asia_low, self.data.Low[-1]])
                self.asia_high = np.nanmax([self.asia_high, self.data.High[-1]])

        if time(2, 0) <= t < time(5, 0):
            self.london_low = np.nanmin([self.london_low, self.data.Low[-1]])
            self.london_high = np.nanmax([self.london_high, self.data.High[-1]])

        # 3. End-of-day close at 16:00 NY time
        if t >= time(16, 0):
            self._cancel_all_orders()
            if self.position:
                self.position.close()
            self.active_setup = None
            return

        # 4. Cancel unfilled limit orders at 11:00 NY time or if price hits target before fill
        if t >= time(11, 0):
            if self.orders:
                self._cancel_all_orders()
            self.active_setup = None

        if self.orders and self.active_setup is not None:
            tp_price = self.active_setup.get("tp")
            if tp_price is not None:
                if self.active_setup["dir"] == "long" and self.data.High[-1] >= tp_price:
                    self._cancel_all_orders()
                    self.active_setup = None
                elif self.active_setup["dir"] == "short" and self.data.Low[-1] <= tp_price:
                    self._cancel_all_orders()
                    self.active_setup = None

        # 5. News blackout check (+/- 15 mins)
        if self._is_news_blackout(ts):
            if self.orders:
                self._cancel_all_orders()
            return

        # Stop processing new setups if already in a trade, pending order, or already traded today
        if self.position or self.orders or self.traded_today:
            if self.position:
                self.traded_today = True
            return

        # Track whether levels get swept prior to 08:30 so they aren't reused as "untaken"
        low_now = self.data.Low[-1]
        high_now = self.data.High[-1]

        if t < time(8, 30):
            if not np.isnan(self.prev_day_low) and low_now < self.prev_day_low:
                self.pdl_taken = True
            if not np.isnan(self.asia_low) and low_now < self.asia_low:
                self.asia_low_taken = True
            if not np.isnan(self.london_low) and low_now < self.london_low:
                self.london_low_taken = True

            if not np.isnan(self.prev_day_high) and high_now > self.prev_day_high:
                self.pdh_taken = True
            if not np.isnan(self.asia_high) and high_now > self.asia_high:
                self.asia_high_taken = True
            if not np.isnan(self.london_high) and high_now > self.london_high:
                self.london_high_taken = True
            return

        # 6. Trading Window: 08:30 - 11:00 NY time
        if not (time(8, 30) <= t < time(11, 0)):
            return

        bias = self.bias_1h[-1]
        if bias == 0:
            return

        # --- BULLISH SETUP (1H Bias == +1) ---
        if bias == 1:
            # Step A: Check for sweep of an untaken low
            swept_level = False
            if not self.pdl_taken and not np.isnan(self.prev_day_low) and low_now < self.prev_day_low:
                self.pdl_taken = True
                swept_level = True
            if not self.asia_low_taken and not np.isnan(self.asia_low) and low_now < self.asia_low:
                self.asia_low_taken = True
                swept_level = True
            if not self.london_low_taken and not np.isnan(self.london_low) and low_now < self.london_low:
                self.london_low_taken = True
                swept_level = True

            if swept_level and not np.isnan(self.last_5m_swing_high):
                self.active_setup = {
                    "dir": "long",
                    "sweep_bar": len(self.data) - 1,
                    "sweep_extreme": low_now,
                    "mss_level": self.last_5m_swing_high,
                    "mss_confirmed": False,
                }
            elif self.active_setup and self.active_setup["dir"] == "long":
                # Update sweep low if price wicks slightly lower before MSS
                if not self.active_setup["mss_confirmed"]:
                    self.active_setup["sweep_extreme"] = min(self.active_setup["sweep_extreme"], low_now)

            # Step B & C: Check MSS within 6 candles and lowest Bullish FVG
            if self.active_setup and self.active_setup["dir"] == "long":
                bars_since_sweep = (len(self.data) - 1) - self.active_setup["sweep_bar"]
                if bars_since_sweep > self.mss_window_bars and not self.active_setup["mss_confirmed"]:
                    self.active_setup = None
                    return

                if self.data.Close[-1] > self.active_setup["mss_level"]:
                    self.active_setup["mss_confirmed"] = True

                if self.active_setup["mss_confirmed"]:
                    # Scan rally bars from sweep_bar to current bar for lowest bullish FVG (C1.High < C3.Low)
                    start_bar = self.active_setup["sweep_bar"]
                    end_bar = len(self.data) - 1
                    lowest_fvg_top = np.nan

                    for b in range(start_bar, end_bar - 1):
                        c1_high = self.data.High[b]
                        c3_low = self.data.Low[b + 2]
                        if c1_high < c3_low:
                            if np.isnan(lowest_fvg_top) or c3_low < lowest_fvg_top:
                                lowest_fvg_top = c3_low

                    if not np.isnan(lowest_fvg_top):
                        entry = lowest_fvg_top
                        sl = self.active_setup["sweep_extreme"] - self.spread_buffer
                        stop_dist = entry - sl
                        if stop_dist > 0:
                            tp = entry + (self.rr_ratio * stop_dist)
                            risk_dollars = self.equity * self.risk_pct
                            units = max(1, int(risk_dollars / stop_dist))
                            self.active_setup["tp"] = tp
                            self.buy(size=units, limit=entry, sl=sl, tp=tp)

        # --- BEARISH SETUP (1H Bias == -1, symmetric rules) ---
        elif bias == -1:
            swept_level = False
            if not self.pdh_taken and not np.isnan(self.prev_day_high) and high_now > self.prev_day_high:
                self.pdh_taken = True
                swept_level = True
            if not self.asia_high_taken and not np.isnan(self.asia_high) and high_now > self.asia_high:
                self.asia_high_taken = True
                swept_level = True
            if not self.london_high_taken and not np.isnan(self.london_high) and high_now > self.london_high:
                self.london_high_taken = True
                swept_level = True

            if swept_level and not np.isnan(self.last_5m_swing_low):
                self.active_setup = {
                    "dir": "short",
                    "sweep_bar": len(self.data) - 1,
                    "sweep_extreme": high_now,
                    "mss_level": self.last_5m_swing_low,
                    "mss_confirmed": False,
                }
            elif self.active_setup and self.active_setup["dir"] == "short":
                if not self.active_setup["mss_confirmed"]:
                    self.active_setup["sweep_extreme"] = max(self.active_setup["sweep_extreme"], high_now)

            if self.active_setup and self.active_setup["dir"] == "short":
                bars_since_sweep = (len(self.data) - 1) - self.active_setup["sweep_bar"]
                if bars_since_sweep > self.mss_window_bars and not self.active_setup["mss_confirmed"]:
                    self.active_setup = None
                    return

                if self.data.Close[-1] < self.active_setup["mss_level"]:
                    self.active_setup["mss_confirmed"] = True

                if self.active_setup["mss_confirmed"]:
                    start_bar = self.active_setup["sweep_bar"]
                    end_bar = len(self.data) - 1
                    highest_fvg_bottom = np.nan

                    for b in range(start_bar, end_bar - 1):
                        c1_low = self.data.Low[b]
                        c3_high = self.data.High[b + 2]
                        if c1_low > c3_high:
                            if np.isnan(highest_fvg_bottom) or c3_high > highest_fvg_bottom:
                                highest_fvg_bottom = c3_high

                    if not np.isnan(highest_fvg_bottom):
                        entry = highest_fvg_bottom
                        sl = self.active_setup["sweep_extreme"] + self.spread_buffer
                        stop_dist = sl - entry
                        if stop_dist > 0:
                            tp = entry - (self.rr_ratio * stop_dist)
                            risk_dollars = self.equity * self.risk_pct
                            units = max(1, int(risk_dollars / stop_dist))
                            self.active_setup["tp"] = tp
                            self.sell(size=units, limit=entry, sl=sl, tp=tp)


# Keep your existing run_strategy_backtest() and save_strategy_result() functions below this line,
# and update the __main__ block to run SessionSweepFvgStrategy on 5m data:

if __name__ == "__main__":
    sample_meta = {
        "id": "ny-session-sweep-fvg-5m",
        "name": "NY Session Liquidity Sweep + MSS + FVG (1H/5m)",
        "source_url": "https://example.com",
        "asset": "EURUSD=X",
        "timeframe": "5m",
        "rules": {
            "indicators": ["1H Fractal Swing Bias", "Session Liquidity (PDL/Asia/London)", "5m FVG"],
            "entry": "1H bias aligned; sweep of untaken PDL/Asia/London level between 08:30-11:00 NY; 5m MSS within 6 bars; buy/sell limit at lowest/highest FVG.",
            "exit": "2R Take Profit, sweep extreme +/- spread Stop Loss, or forced close at 16:00 NY.",
            "stop_loss": "Below/above sweep extreme + spread buffer",
            "take_profit": "2R (twice stop distance)",
        },
    }

    print("Fetching 5m historical data in NY timezone...")
    df_5m = fetch_ohlcv(symbol=sample_meta["asset"], timeframe="5m")

    print("Running deterministic backtest (70% IS / 30% OOS)...")
    # Note: Set commission=0.0 if spread_buffer already models your broker's spread cost
    backtest_output = run_strategy_backtest(
        SessionSweepFvgStrategy,
        sample_meta,
        df_5m,
        commission=0.0,
    )
    save_strategy_result(backtest_output)
