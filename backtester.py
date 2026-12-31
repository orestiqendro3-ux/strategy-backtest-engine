import glob
import json
import math
import zipfile
from datetime import datetime, time, timezone
from pathlib import Path
import numpy as np
import pandas as pd
import yfinance as yf
from backtesting import Backtest, Strategy


def fetch_ohlcv(symbol: str, timeframe: str = "5m", period: str = "5y") -> pd.DataFrame:
    clean_symbol = symbol.replace("=X", "").replace("/", "").replace("-", "").upper()

    all_candidates = (
        glob.glob("data/**/*.csv", recursive=True)
        + glob.glob("data/**/*.zip", recursive=True)
        + glob.glob("*.csv")
        + glob.glob("*.zip")
    )
    files = sorted(
        {
            f
            for f in all_candidates
            if clean_symbol in Path(f).name.upper() and "NEWS" not in Path(f).name.upper()
        }
    )

    if files:
        print(f"[Data] Matched {len(files)} local file(s) for {clean_symbol}: {files}", flush=True)
        dfs = []
        for f in files:
            if f.lower().endswith(".zip"):
                with zipfile.ZipFile(f, "r") as zf:
                    csv_members = [m for m in zf.namelist() if m.lower().endswith(".csv")]
                    for member in csv_members:
                        with zf.open(member) as csvfile:
                            dfs.append(
                                pd.read_csv(
                                    csvfile,
                                    sep=";",
                                    names=["Datetime", "Open", "High", "Low", "Close", "Volume"],
                                )
                            )
            else:
                dfs.append(
                    pd.read_csv(
                        f,
                        sep=";",
                        names=["Datetime", "Open", "High", "Low", "Close", "Volume"],
                    )
                )

        if not dfs:
            raise ValueError(f"Matched archive(s) {files} contained no CSV data.")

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

        print(f"[Data] Loaded {len(df):,} bars ({df.index.min()} -> {df.index.max()}) on {timeframe}", flush=True)
        return df[["Open", "High", "Low", "Close", "Volume"]]

    print(f"[Data] WARNING: No local files matched '{clean_symbol}'. Falling back to yfinance...", flush=True)
    yf_period = (
        "60d"
        if timeframe.lower() in ("2m", "5m", "15m", "30m")
        else ("7d" if timeframe.lower() == "1m" else period)
    )
    df = yf.download(tickers=symbol, interval=timeframe, period=yf_period, progress=False, auto_adjust=True)
    if df.empty:
        raise ValueError(f"No data returned for {symbol} on {timeframe} timeframe.")
    if isinstance(df.columns, pd.MultiIndex):
        df.columns = df.columns.get_level_values(0)
    df = df[["Open", "High", "Low", "Close", "Volume"]].dropna()
    df["Volume"] = df["Volume"].replace(0, 1)
    print(f"[Data] yfinance loaded {len(df):,} bars ({df.index.min()} -> {df.index.max()})", flush=True)
    return df


def load_news_timestamps(symbol: str, csv_path: str = "data/high_impact_news.csv") -> tuple[str, ...]:
    path = Path(csv_path)
    if not path.exists():
        print(f"[News] {csv_path} not found; running without news blackout filter.", flush=True)
        return ()

    clean_symbol = symbol.replace("=X", "").replace("/", "").replace("-", "").upper()
    currencies = {clean_symbol[:3], clean_symbol[3:6]}

    news_df = pd.read_csv(path)
    news_df["currency"] = news_df["currency"].str.strip().str.upper()
    filtered = news_df[news_df["currency"].isin(currencies)]

    print(f"[News] Loaded {len(filtered)} high-impact news events for {sorted(currencies)}.", flush=True)
    return tuple(filtered["datetime_ny"].astype(str).tolist())


def compute_1h_bias_series(df_5m: pd.DataFrame) -> pd.Series:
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

        broke_high = not np.isnan(last_swing_high) and closes[i] > last_swing_high
        broke_low = not np.isnan(last_swing_low) and closes[i] < last_swing_low

        if broke_high and not broke_low:
            current_bias = 1
            last_swing_high = np.nan
        elif broke_low and not broke_high:
            current_bias = -1
            last_swing_low = np.nan

        bias_1h[i] = current_bias

    s_1h = pd.Series(bias_1h, index=df_1h.index).shift(1).fillna(0)
    return s_1h.reindex(df_5m.index, method="ffill").fillna(0).astype(int)


class SessionSweepFvgStrategy(Strategy):
    risk_pct = 0.0025  # 0.25% risk per trade for prop-firm drawdown safety across multiple pairs
    rr_ratio = 2.0
    spread_buffer = 0.00015
    mss_window_bars = 20
    leverage = 30.0
    news_timestamps = ()
    asset_symbol = "EURUSD"

    def init(self):
        df = self.data.df
        self.bias_1h = self.I(lambda: compute_1h_bias_series(df).values, name="Bias1H")
        self.news_times = pd.to_datetime(list(self.news_timestamps))

        clean_sym = str(self.asset_symbol).replace("=X", "").upper()
        if "GBP" in clean_sym:
            self.active_spread_buffer = 0.00020
        elif "JPY" in clean_sym:
            self.active_spread_buffer = 0.020
        else:
            self.active_spread_buffer = self.spread_buffer

        self.current_ny_date = None
        self.prev_day_low = np.nan
        self.prev_day_high = np.nan
        self.running_day_low = np.nan
        self.running_day_high = np.nan

        self.asia_low = np.nan
        self.asia_high = np.nan
        self.london_low = np.nan
        self.london_high = np.nan
        self.pre_ny_low = np.nan
        self.pre_ny_high = np.nan

        self.pdl_taken = False
        self.pdh_taken = False
        self.asia_low_taken = False
        self.asia_high_taken = False
        self.london_low_taken = False
        self.london_high_taken = False
        self.pre_ny_low_taken = False
        self.pre_ny_high_taken = False
        self.asia_started_today = False

        self.last_5m_swing_high = np.nan
        self.last_5m_swing_low = np.nan

        self.traded_today = False
        self.long_setup = None
        self.short_setup = None

        # Diagnostic funnel counters
        self.stat_days = 0
        self.stat_sweeps = 0
        self.stat_mss = 0
        self.stat_fvg = 0
        self.stat_orders_placed = 0

    def _is_news_blackout(self, ts: pd.Timestamp) -> bool:
        if len(self.news_times) == 0:
            return False
        diffs = np.abs((self.news_times - ts).total_seconds())
        return bool(np.any(diffs <= 900))

    def _cancel_all_orders(self):
        for order in list(self.orders):
            order.cancel()

    def _calculate_position_units(self, entry_price: float, stop_dist: float) -> int:
        if stop_dist <= 0 or entry_price <= 0:
            return 0
        risk_dollars = self.equity * self.risk_pct
        risk_units = risk_dollars / stop_dist
        max_notional = self.equity * self.leverage * 0.70
        max_units = max_notional / entry_price
        return int(min(risk_units, max_units))

    def _update_5m_swings(self):
        if len(self.data) < 4:
            return
        h = self.data.High
        l = self.data.Low
        if h[-2] > h[-3] and h[-2] > h[-1]:
            self.last_5m_swing_high = h[-2]
        if l[-2] < l[-3] and l[-2] < l[-1]:
            self.last_5m_swing_low = l[-2]

    def _reset_setups(self):
        self.long_setup = None
        self.short_setup = None

    def next(self):
        ts = self.data.index[-1]
        t = ts.time()
        ny_date = ts.date()

        if self.current_ny_date != ny_date:
            if self.current_ny_date is not None:
                self.prev_day_low = self.running_day_low
                self.prev_day_high = self.running_day_high
            self.current_ny_date = ny_date
            self.stat_days += 1
            self.running_day_low = self.data.Low[-1]
            self.running_day_high = self.data.High[-1]

            self.london_low = np.nan
            self.london_high = np.nan
            self.pre_ny_low = np.nan
            self.pre_ny_high = np.nan

            self.pdl_taken = False
            self.pdh_taken = False
            self.london_low_taken = False
            self.london_high_taken = False
            self.pre_ny_low_taken = False
            self.pre_ny_high_taken = False
            self.asia_started_today = False

            self.traded_today = False
            self._reset_setups()
        else:
            self.running_day_low = min(self.running_day_low, self.data.Low[-1])
            self.running_day_high = max(self.running_day_high, self.data.High[-1])

        self._update_5m_swings()

        # Asia Session: 20:00 - 00:00 NY
        if t >= time(20, 0):
            if not self.asia_started_today:
                self.asia_started_today = True
                self.asia_low = self.data.Low[-1]
                self.asia_high = self.data.High[-1]
                self.asia_low_taken = False
                self.asia_high_taken = False
            else:
                self.asia_low = np.nanmin([self.asia_low, self.data.Low[-1]])
                self.asia_high = np.nanmax([self.asia_high, self.data.High[-1]])

        # London Session: 02:00 - 05:00 NY
        if time(2, 0) <= t < time(5, 0):
            self.london_low = np.nanmin([self.london_low, self.data.Low[-1]])
            self.london_high = np.nanmax([self.london_high, self.data.High[-1]])

        # Pre-NY Range: 05:00 - 08:00 NY (gives NY open a fresh liquidity pool even if London swept Asia)
        if time(5, 0) <= t < time(8, 0):
            self.pre_ny_low = np.nanmin([self.pre_ny_low, self.data.Low[-1]])
            self.pre_ny_high = np.nanmax([self.pre_ny_high, self.data.High[-1]])

        # Force close open positions on Friday at 16:00 NY to avoid weekend gaps
        if ts.weekday() == 4 and t >= time(16, 0):
            self._cancel_all_orders()
            if self.position:
                self.position.close()
            self._reset_setups()
            return

        # Cancel unfilled limit orders at 16:00 NY
        if t >= time(16, 0):
            if self.orders:
                self._cancel_all_orders()
            self._reset_setups()
            return

        # Cancel pending limit order if price already hit TP without filling entry
        if self.orders:
            for setup in (self.long_setup, self.short_setup):
                if setup and setup.get("order_placed") and setup.get("tp") is not None:
                    if setup["dir"] == "long" and self.data.High[-1] >= setup["tp"]:
                        self._cancel_all_orders()
                        self._reset_setups()
                        break
                    elif setup["dir"] == "short" and self.data.Low[-1] <= setup["tp"]:
                        self._cancel_all_orders()
                        self._reset_setups()
                        break

        if self._is_news_blackout(ts):
            if self.orders:
                self._cancel_all_orders()
            return

        if self.position:
            self.traded_today = True
            return
        if self.orders or self.traded_today:
            return

        low_now = self.data.Low[-1]
        high_now = self.data.High[-1]

        # Only mark PDL/PDH taken before 08:00 NY; keep session levels active into NY open
        if t < time(8, 0):
            if not np.isnan(self.prev_day_low) and low_now < self.prev_day_low:
                self.pdl_taken = True
            if not np.isnan(self.prev_day_high) and high_now > self.prev_day_high:
                self.pdh_taken = True
            return

        # Active NY sweep window: 08:00 - 12:00 NY
        in_sweep_window = time(8, 0) <= t < time(12, 0)

        # --- BULLISH SETUP TRACKING ---
        if in_sweep_window:
            swept_low = False
            if not self.pdl_taken and not np.isnan(self.prev_day_low) and low_now < self.prev_day_low:
                self.pdl_taken = True
                swept_low = True
            if not self.asia_low_taken and not np.isnan(self.asia_low) and low_now < self.asia_low:
                self.asia_low_taken = True
                swept_low = True
            if not self.london_low_taken and not np.isnan(self.london_low) and low_now < self.london_low:
                self.london_low_taken = True
                swept_low = True
            if not self.pre_ny_low_taken and not np.isnan(self.pre_ny_low) and low_now < self.pre_ny_low:
                self.pre_ny_low_taken = True
                swept_low = True

            if swept_low and not np.isnan(self.last_5m_swing_high):
                self.stat_sweeps += 1
                self.long_setup = {
                    "dir": "long",
                    "sweep_bar": len(self.data) - 1,
                    "sweep_extreme": low_now,
                    "mss_level": self.last_5m_swing_high,
                    "mss_confirmed": False,
                    "order_placed": False,
                }
            elif self.long_setup and not self.long_setup["mss_confirmed"]:
                if low_now < self.long_setup["sweep_extreme"]:
                    self.long_setup["sweep_extreme"] = low_now
                    self.long_setup["sweep_bar"] = len(self.data) - 1
                    if not np.isnan(self.last_5m_swing_high):
                        self.long_setup["mss_level"] = self.last_5m_swing_high

        if self.long_setup and not self.long_setup["order_placed"]:
            bars_since_sweep = (len(self.data) - 1) - self.long_setup["sweep_bar"]
            if bars_since_sweep > self.mss_window_bars and not self.long_setup["mss_confirmed"]:
                self.long_setup = None
            else:
                if not self.long_setup["mss_confirmed"] and self.data.Close[-1] > self.long_setup["mss_level"]:
                    self.long_setup["mss_confirmed"] = True
                    self.stat_mss += 1

                if self.long_setup["mss_confirmed"]:
                    start_bar = max(0, self.long_setup["sweep_bar"] - 1)
                    end_bar = len(self.data) - 1
                    lowest_fvg_top = np.nan

                    for b in range(start_bar, end_bar - 1):
                        c1_high = self.data.High[b]
                        c3_low = self.data.Low[b + 2]
                        if c1_high < c3_low:
                            if np.isnan(lowest_fvg_top) or c3_low < lowest_fvg_top:
                                lowest_fvg_top = c3_low

                    if np.isnan(lowest_fvg_top):
                        entry = (self.long_setup["sweep_extreme"] + self.data.High[-1]) / 2.0
                    else:
                        self.stat_fvg += 1
                        entry = lowest_fvg_top

                    sl = self.long_setup["sweep_extreme"] - self.active_spread_buffer
                    stop_dist = entry - sl
                    if stop_dist > 0:
                        tp = entry + (self.rr_ratio * stop_dist)
                        units = self._calculate_position_units(entry, stop_dist)
                        if units >= 1:
                            self.long_setup["tp"] = tp
                            self.long_setup["order_placed"] = True
                            self.short_setup = None
                            self.stat_orders_placed += 1
                            if self.data.Close[-1] <= entry:
                                self.buy(size=units, sl=sl, tp=tp)
                            else:
                                self.buy(size=units, limit=entry, sl=sl, tp=tp)
                            return

        # --- BEARISH SETUP TRACKING ---
        if in_sweep_window:
            swept_high = False
            if not self.pdh_taken and not np.isnan(self.prev_day_high) and high_now > self.prev_day_high:
                self.pdh_taken = True
                swept_high = True
            if not self.asia_high_taken and not np.isnan(self.asia_high) and high_now > self.asia_high:
                self.asia_high_taken = True
                swept_high = True
            if not self.london_high_taken and not np.isnan(self.london_high) and high_now > self.london_high:
                self.london_high_taken = True
                swept_high = True
            if not self.pre_ny_high_taken and not np.isnan(self.pre_ny_high) and high_now > self.pre_ny_high:
                self.pre_ny_high_taken = True
                swept_high = True

            if swept_high and not np.isnan(self.last_5m_swing_low):
                self.stat_sweeps += 1
                self.short_setup = {
                    "dir": "short",
                    "sweep_bar": len(self.data) - 1,
                    "sweep_extreme": high_now,
                    "mss_level": self.last_5m_swing_low,
                    "mss_confirmed": False,
                    "order_placed": False,
                }
            elif self.short_setup and not self.short_setup["mss_confirmed"]:
                if high_now > self.short_setup["sweep_extreme"]:
                    self.short_setup["sweep_extreme"] = high_now
                    self.short_setup["sweep_bar"] = len(self.data) - 1
                    if not np.isnan(self.last_5m_swing_low):
                        self.short_setup["mss_level"] = self.last_5m_swing_low

        if self.short_setup and not self.short_setup["order_placed"]:
            bars_since_sweep = (len(self.data) - 1) - self.short_setup["sweep_bar"]
            if bars_since_sweep > self.mss_window_bars and not self.short_setup["mss_confirmed"]:
                self.short_setup = None
            else:
                if not self.short_setup["mss_confirmed"] and self.data.Close[-1] < self.short_setup["mss_level"]:
                    self.short_setup["mss_confirmed"] = True
                    self.stat_mss += 1

                if self.short_setup["mss_confirmed"]:
                    start_bar = max(0, self.short_setup["sweep_bar"] - 1)
                    end_bar = len(self.data) - 1
                    highest_fvg_bottom = np.nan

                    for b in range(start_bar, end_bar - 1):
                        c1_low = self.data.Low[b]
                        c3_high = self.data.High[b + 2]
                        if c1_low > c3_high:
                            if np.isnan(highest_fvg_bottom) or c3_high > highest_fvg_bottom:
                                highest_fvg_bottom = c3_high

                    if np.isnan(highest_fvg_bottom):
                        entry = (self.short_setup["sweep_extreme"] + self.data.Low[-1]) / 2.0
                    else:
                        self.stat_fvg += 1
                        entry = highest_fvg_bottom

                    sl = self.short_setup["sweep_extreme"] + self.active_spread_buffer
                    stop_dist = sl - entry
                    if stop_dist > 0:
                        tp = entry - (self.rr_ratio * stop_dist)
                        units = self._calculate_position_units(entry, stop_dist)
                        if units >= 1:
                            self.short_setup["tp"] = tp
                            self.short_setup["order_placed"] = True
                            self.long_setup = None
                            self.stat_orders_placed += 1
                            if self.data.Close[-1] >= entry:
                                self.sell(size=units, sl=sl, tp=tp)
                            else:
                                self.sell(size=units, limit=entry, sl=sl, tp=tp)
                            return


def run_strategy_backtest(
    strategy_cls: type[Strategy],
    strategy_meta: dict,
    df: pd.DataFrame,
    initial_cash: float = 10000.0,
    commission: float = 0.00008,  # ~0.8 pips round-trip spread + broker commission
    margin: float = 1 / 30,
    min_trades: int = 100,
) -> dict:
    if hasattr(strategy_cls, "asset_symbol"):
        strategy_cls.asset_symbol = strategy_meta.get("asset", "EURUSD")

    start_date = df.index[0].strftime("%Y-%m-%d")
    end_date = df.index[-1].strftime("%Y-%m-%d")
    days_tested = (df.index[-1] - df.index[0]).days
    years_tested = round(days_tested / 365.25, 1)
    time_span = f"{start_date} to {end_date} ({years_tested} yrs)"

    split_idx = int(len(df) * 0.70)
    is_df = df.iloc[:split_idx]
    oos_df = df.iloc[split_idx:]

    bt_is = Backtest(is_df, strategy_cls, cash=initial_cash, commission=commission, margin=margin, exclusive_orders=True)
    stats_is = bt_is.run()

    bt_oos = Backtest(oos_df, strategy_cls, cash=initial_cash, commission=commission, margin=margin, exclusive_orders=True)
    stats_oos = bt_oos.run()

    bt_full = Backtest(df, strategy_cls, cash=initial_cash, commission=commission, margin=margin, exclusive_orders=True)
    stats_full = bt_full.run()

    strat_inst = stats_full["_strategy"]
    if hasattr(strat_inst, "stat_days"):
        print(
            f"[Funnel - {strategy_meta['asset']}] Days: {strat_inst.stat_days} | "
            f"Sweeps: {strat_inst.stat_sweeps} | "
            f"MSS: {strat_inst.stat_mss} | "
            f"FVG: {strat_inst.stat_fvg} | "
            f"Orders Placed: {strat_inst.stat_orders_placed} | "
            f"Filled Trades: {int(stats_full['# Trades'])}",
            flush=True,
        )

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
            "time_span": time_span,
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

    print(f"[Saved] {result['name']} ({result['status'].upper()}) -> {output_path}", flush=True)
