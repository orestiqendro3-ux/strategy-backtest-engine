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


def fetch_ohlcv(symbol: str, timeframe: str = "30m", period: str = "5y") -> pd.DataFrame:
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


def compute_1h_bias_series(df_ltf: pd.DataFrame) -> pd.Series:
    df_1h = (
        df_ltf.resample("1h")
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
    return s_1h.reindex(df_ltf.index, method="ffill").fillna(0).astype(int)


class SessionSweepFvgStrategy(Strategy):
    # --- Prop Firm Risk & Compliance Parameters ---
    risk_pct = 0.005              # 0.50% base risk per trade (8-10 net wins = 8-10% phase target)
    dd_throttle_pct = 0.035       # Cut risk in half (0.25%) once drawdown from peak exceeds 3.5%
    max_daily_loss_pct = 0.020    # -2.0% daily circuit breaker (protects 4-5% prop daily loss limit)
    max_total_dd_pct = 0.075      # Hard kill-switch at 7.5% drawdown (protects 8-10% overall limit)
    intraday_only = True          # Close all positions at 16:00 NY daily (no overnight swap/rollover spikes)
    close_before_news = True      # Flatten open positions 15 mins before high-impact news
    no_friday_entries = True      # Block new entries on Fridays

    # --- Strategy Execution Parameters ---
    rr_ratio = 2.25               # Net R:R target compensated for fees & EOD closes
    commission_rate = 0.00008     # Matches Backtest(..., commission=0.00008)
    spread_buffer = 0.00015
    mss_window_mins = 180         # 6 bars on 30m, 12 bars on 15m
    fvg_post_mss_bars = 2         # Allow up to 2 bars after MSS for displacement FVG to close
    limit_expiry_mins = 90
    use_fvg_limit = False         # Immediate execution on FVG confirmation close
    require_reclaim = False
    allow_pd_counter_bias = True
    leverage = 30.0
    news_timestamps = ()
    asset_symbol = "EURUSD"

    def init(self):
        df = self.data.df
        self.bias_1h = self.I(lambda: compute_1h_bias_series(df).values, name="Bias1H")
        self.news_times = pd.to_datetime(list(self.news_timestamps))

        if len(df) >= 2:
            diffs = df.index.to_series().diff().dropna().dt.total_seconds() / 60.0
            self.bar_mins = max(1, int(round(float(diffs.median()))))
        else:
            self.bar_mins = 30

        self.mss_window_bars = max(2, int(round(self.mss_window_mins / self.bar_mins)))
        self.limit_expiry_bars = max(2, int(round(self.limit_expiry_mins / self.bar_mins)))
        self.lookback_swing_bars = max(3, int(round(30 / self.bar_mins)))

        tf_scale = 1.6 if self.bar_mins >= 15 else 1.0

        clean_sym = str(self.asset_symbol).replace("=X", "").upper()
        if "GBP" in clean_sym:
            self.active_spread_buffer = 0.00020
            self.min_stop_dist = 0.0008
            self.max_stop_dist = 0.0045 * tf_scale
            self.max_mss_dist = 0.0024 * tf_scale
        elif "JPY" in clean_sym:
            self.active_spread_buffer = 0.020
            self.min_stop_dist = 0.08
            self.max_stop_dist = 0.45 * tf_scale
            self.max_mss_dist = 0.24 * tf_scale
        else:
            self.active_spread_buffer = self.spread_buffer
            self.min_stop_dist = 0.0007
            self.max_stop_dist = 0.0040 * tf_scale
            self.max_mss_dist = 0.0022 * tf_scale

        # Prop Firm Equity & Drawdown Trackers
        self.peak_equity = float(self.equity)
        self.day_start_equity = float(self.equity)
        self.daily_halted = False
        self.account_halted = False

        self.current_ny_date = None
        self.prev_day_low = np.nan
        self.prev_day_high = np.nan
        self.running_day_low = np.nan
        self.running_day_high = np.nan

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
        self.asia_started_today = False

        self.last_ltf_swing_high = np.nan
        self.last_ltf_swing_low = np.nan

        self.session_traded = set()
        self.long_setup = None
        self.short_setup = None
        self.pending_order_bar = None
        self.pending_order_session = None

        self.stat_days = 0
        self.stat_sweeps = 0
        self.stat_mss = 0
        self.stat_fvg = 0
        self.stat_orders_placed = 0
        self.stat_daily_halts = 0

    def _is_news_blackout(self, ts: pd.Timestamp) -> bool:
        if len(self.news_times) == 0:
            return False
        diffs = np.abs((self.news_times - ts).total_seconds())
        return bool(np.any(diffs <= 900))

    def _cancel_all_orders(self):
        for order in list(self.orders):
            order.cancel()
        self.pending_order_bar = None
        self.pending_order_session = None

    def _get_effective_risk_pct(self) -> float:
        current_dd = (self.peak_equity - self.equity) / self.peak_equity if self.peak_equity > 0 else 0.0
        if current_dd >= self.dd_throttle_pct:
            return self.risk_pct * 0.5  # Step down from 0.50% to 0.25% during drawdown recovery
        return self.risk_pct

    def _calculate_position_units(self, entry_price: float, stop_dist: float) -> int:
        if stop_dist <= 0 or entry_price <= 0:
            return 0
        eff_risk = self._get_effective_risk_pct()
        risk_dollars = self.equity * eff_risk
        risk_units = risk_dollars / stop_dist
        max_notional = self.equity * self.leverage * 0.70
        max_units = max_notional / entry_price
        return int(min(risk_units, max_units))

    def _compute_net_tp_distance(self, entry_price: float, stop_dist: float) -> float:
        round_trip_fee = 2.0 * self.commission_rate * entry_price
        net_loss_equiv = stop_dist + round_trip_fee
        return (self.rr_ratio * net_loss_equiv) + round_trip_fee

    def _update_ltf_swings(self):
        if len(self.data) < 4:
            return
        h = self.data.High
        l = self.data.Low
        if h[-2] > h[-3] and h[-2] > h[-1]:
            self.last_ltf_swing_high = h[-2]
        if l[-2] < l[-3] and l[-2] < l[-1]:
            self.last_ltf_swing_low = l[-2]

    def _reset_setups(self):
        self.long_setup = None
        self.short_setup = None

    def _get_active_session(self, t: time):
        if time(2, 0) <= t < time(5, 0):
            return "london"
        if time(8, 0) <= t < time(11, 30):
            return "ny"
        return None

    def next(self):
        ts = self.data.index[-1]
        t = ts.time()
        ny_date = ts.date()

        # Update High-Water Mark & Check Prop Firm Max Drawdown Kill-Switch
        if self.equity > self.peak_equity:
            self.peak_equity = float(self.equity)

        total_dd = (self.peak_equity - self.equity) / self.peak_equity if self.peak_equity > 0 else 0.0
        if total_dd >= self.max_total_dd_pct:
            self.account_halted = True
            self._cancel_all_orders()
            if self.position:
                self.position.close()
            self._reset_setups()
            return

        if self.account_halted:
            return

        # New NY Day Rollover
        if self.current_ny_date != ny_date:
            if self.current_ny_date is not None:
                self.prev_day_low = self.running_day_low
                self.prev_day_high = self.running_day_high
            self.current_ny_date = ny_date
            self.stat_days += 1

            self.day_start_equity = float(self.equity)
            self.daily_halted = False

            self.running_day_low = self.data.Low[-1]
            self.running_day_high = self.data.High[-1]

            self.london_low = np.nan
            self.london_high = np.nan

            self.pdl_taken = False
            self.pdh_taken = False
            self.london_low_taken = False
            self.london_high_taken = False
            self.asia_started_today = False

            self.session_traded = set()
            self._cancel_all_orders()
            self._reset_setups()
        else:
            self.running_day_low = min(self.running_day_low, self.data.Low[-1])
            self.running_day_high = max(self.running_day_high, self.data.High[-1])

        # Check Prop Firm Daily Loss Circuit Breaker (-2.0% intraday loss limit)
        daily_loss = (self.day_start_equity - self.equity) / self.day_start_equity if self.day_start_equity > 0 else 0.0
        if not self.daily_halted and daily_loss >= self.max_daily_loss_pct:
            self.daily_halted = True
            self.stat_daily_halts += 1
            self._cancel_all_orders()
            if self.position:
                self.position.close()
            self._reset_setups()
            return

        if self.daily_halted:
            return

        self._update_ltf_swings()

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

        # Track London Session range while building
        if time(2, 0) <= t < time(5, 0):
            self.london_low = np.nanmin([self.london_low, self.data.Low[-1]])
            self.london_high = np.nanmax([self.london_high, self.data.High[-1]])

        # Intraday EOD Flatten at 16:00 NY (avoids 17:00 NY rollover spread spikes & swap fees)
        if self.intraday_only and t >= time(16, 0):
            self._cancel_all_orders()
            if self.position:
                self.position.close()
            self._reset_setups()
            return

        # Weekend Flatten on Friday at 16:00 NY (if intraday_only is False)
        if ts.weekday() == 4 and t >= time(16, 0):
            self._cancel_all_orders()
            if self.position:
                self.position.close()
            self._reset_setups()
            return

        # High-Impact News Compliance (cancel orders & optionally flatten open positions)
        if self._is_news_blackout(ts):
            if self.orders:
                self._cancel_all_orders()
            if self.close_before_news and self.position:
                self.position.close()
            self._reset_setups()
            return

        active_sess = self._get_active_session(t)

        if active_sess is None:
            self._reset_setups()

        if self.position:
            if self.pending_order_session:
                self.session_traded.add(self.pending_order_session)
                self.pending_order_session = None
            elif active_sess:
                self.session_traded.add(active_sess)
            self.pending_order_bar = None

            if self.trades:
                trade = self.trades[-1]
                if not getattr(trade, "_rr_adjusted", False) and trade.sl is not None:
                    actual_entry = trade.entry_price
                    actual_risk = abs(actual_entry - trade.sl)
                    if actual_risk > 0:
                        tp_dist = self._compute_net_tp_distance(actual_entry, actual_risk)
                        if trade.is_long:
                            trade.tp = actual_entry + tp_dist
                        else:
                            trade.tp = actual_entry - tp_dist
                    trade._rr_adjusted = True
            return

        if self.orders:
            if self.pending_order_bar is not None:
                bars_waiting = (len(self.data) - 1) - self.pending_order_bar
                if bars_waiting >= self.limit_expiry_bars or active_sess is None:
                    self._cancel_all_orders()
            return

        # Enforce No-Friday New Entries rule
        if self.no_friday_entries and ts.weekday() == 4:
            self._reset_setups()
            return

        if active_sess is None or active_sess in self.session_traded:
            return

        low_now = self.data.Low[-1]
        high_now = self.data.High[-1]
        close_now = self.data.Close[-1]
        htf_bias = self.bias_1h[-1]
        lb = self.lookback_swing_bars
        cur_bar = len(self.data) - 1

        # --- BULLISH SETUP ---
        swept_pdl = False
        swept_intraday_low = False

        if not self.pdl_taken and not np.isnan(self.prev_day_low) and low_now < self.prev_day_low:
            self.pdl_taken = True
            if not self.require_reclaim or close_now > self.prev_day_low:
                swept_pdl = True
        if not self.asia_low_taken and not np.isnan(self.asia_low) and low_now < self.asia_low:
            self.asia_low_taken = True
            if not self.require_reclaim or close_now > self.asia_low:
                swept_intraday_low = True
        if active_sess == "ny" and not self.london_low_taken and not np.isnan(self.london_low) and low_now < self.london_low:
            self.london_low_taken = True
            if not self.require_reclaim or close_now > self.london_low:
                swept_intraday_low = True

        bull_bias_ok = (htf_bias != -1) or (self.allow_pd_counter_bias and swept_pdl)

        if bull_bias_ok and (swept_pdl or swept_intraday_low) and len(self.data) > lb:
            recent_high = float(np.max(self.data.High[-lb:-1]))
            mss_target = self.last_ltf_swing_high
            if np.isnan(mss_target) or (mss_target - low_now) > self.max_mss_dist or mss_target <= close_now:
                mss_target = recent_high

            self.stat_sweeps += 1
            self.long_setup = {
                "dir": "long",
                "session": active_sess,
                "sweep_bar": cur_bar,
                "sweep_extreme": low_now,
                "mss_level": mss_target,
                "mss_bar": None,
            }
        elif self.long_setup and self.long_setup["mss_bar"] is None:
            if low_now < self.long_setup["sweep_extreme"] and len(self.data) > lb:
                self.long_setup["sweep_extreme"] = low_now
                self.long_setup["sweep_bar"] = cur_bar
                recent_high = float(np.max(self.data.High[-lb:-1]))
                mss_target = self.last_ltf_swing_high
                if np.isnan(mss_target) or (mss_target - low_now) > self.max_mss_dist or mss_target <= close_now:
                    mss_target = recent_high
                self.long_setup["mss_level"] = mss_target

        if self.long_setup:
            if self.long_setup["mss_bar"] is None:
                if (cur_bar - self.long_setup["sweep_bar"]) > self.mss_window_bars:
                    self.long_setup = None
                elif close_now > self.long_setup["mss_level"]:
                    self.long_setup["mss_bar"] = cur_bar
                    self.stat_mss += 1

            if self.long_setup and self.long_setup["mss_bar"] is not None:
                if (cur_bar - self.long_setup["mss_bar"]) > self.fvg_post_mss_bars:
                    self.long_setup = None
                else:
                    start_bar = max(0, self.long_setup["sweep_bar"] - 1)
                    fvg_top = None
                    for b in range(cur_bar - 2, start_bar - 1, -1):
                        if self.data.High[b] < self.data.Low[b + 2]:
                            fvg_top = float(self.data.Low[b + 2])
                            break

                    if fvg_top is not None:
                        setup_session = self.long_setup["session"]
                        sweep_extreme = self.long_setup["sweep_extreme"]
                        self.long_setup = None
                        self.stat_fvg += 1
                        sl = sweep_extreme - self.active_spread_buffer

                        if self.use_fvg_limit and fvg_top < close_now:
                            entry = fvg_top
                            stop_dist = entry - sl
                            if self.min_stop_dist <= stop_dist <= self.max_stop_dist:
                                tp = entry + self._compute_net_tp_distance(entry, stop_dist)
                                units = self._calculate_position_units(entry, stop_dist)
                                if units >= 1:
                                    self.pending_order_bar = cur_bar
                                    self.pending_order_session = setup_session
                                    self.short_setup = None
                                    self.stat_orders_placed += 1
                                    self.buy(size=units, limit=entry, sl=sl, tp=tp)
                                    return
                        else:
                            entry = close_now
                            stop_dist = entry - sl
                            if self.min_stop_dist <= stop_dist <= self.max_stop_dist:
                                tp = entry + self._compute_net_tp_distance(entry, stop_dist)
                                units = self._calculate_position_units(entry, stop_dist)
                                if units >= 1:
                                    self.session_traded.add(setup_session)
                                    self.short_setup = None
                                    self.stat_orders_placed += 1
                                    self.buy(size=units, sl=sl, tp=tp)
                                    return

        # --- BEARISH SETUP ---
        swept_pdh = False
        swept_intraday_high = False

        if not self.pdh_taken and not np.isnan(self.prev_day_high) and high_now > self.prev_day_high:
            self.pdh_taken = True
            if not self.require_reclaim or close_now < self.prev_day_high:
                swept_pdh = True
        if not self.asia_high_taken and not np.isnan(self.asia_high) and high_now > self.asia_high:
            self.asia_high_taken = True
            if not self.require_reclaim or close_now < self.asia_high:
                swept_intraday_high = True
        if active_sess == "ny" and not self.london_high_taken and not np.isnan(self.london_high) and high_now > self.london_high:
            self.london_high_taken = True
            if not self.require_reclaim or close_now < self.london_high:
                swept_intraday_high = True

        bear_bias_ok = (htf_bias != 1) or (self.allow_pd_counter_bias and swept_pdh)

        if bear_bias_ok and (swept_pdh or swept_intraday_high) and len(self.data) > lb:
            recent_low = float(np.min(self.data.Low[-lb:-1]))
            mss_target = self.last_ltf_swing_low
            if np.isnan(mss_target) or (high_now - mss_target) > self.max_mss_dist or mss_target >= close_now:
                mss_target = recent_low

            self.stat_sweeps += 1
            self.short_setup = {
                "dir": "short",
                "session": active_sess,
                "sweep_bar": cur_bar,
                "sweep_extreme": high_now,
                "mss_level": mss_target,
                "mss_bar": None,
            }
        elif self.short_setup and self.short_setup["mss_bar"] is None:
            if high_now > self.short_setup["sweep_extreme"] and len(self.data) > lb:
                self.short_setup["sweep_extreme"] = high_now
                self.short_setup["sweep_bar"] = cur_bar
                recent_low = float(np.min(self.data.Low[-lb:-1]))
                mss_target = self.last_ltf_swing_low
                if np.isnan(mss_target) or (high_now - mss_target) > self.max_mss_dist or mss_target >= close_now:
                    mss_target = recent_low
                self.short_setup["mss_level"] = mss_target

        if self.short_setup:
            if self.short_setup["mss_bar"] is None:
                if (cur_bar - self.short_setup["sweep_bar"]) > self.mss_window_bars:
                    self.short_setup = None
                elif close_now < self.short_setup["mss_level"]:
                    self.short_setup["mss_bar"] = cur_bar
                    self.stat_mss += 1

            if self.short_setup and self.short_setup["mss_bar"] is not None:
                if (cur_bar - self.short_setup["mss_bar"]) > self.fvg_post_mss_bars:
                    self.short_setup = None
                else:
                    start_bar = max(0, self.short_setup["sweep_bar"] - 1)
                    fvg_bottom = None
                    for b in range(cur_bar - 2, start_bar - 1, -1):
                        if self.data.Low[b] > self.data.High[b + 2]:
                            fvg_bottom = float(self.data.High[b + 2])
                            break

                    if fvg_bottom is not None:
                        setup_session = self.short_setup["session"]
                        sweep_extreme = self.short_setup["sweep_extreme"]
                        self.short_setup = None
                        self.stat_fvg += 1
                        sl = sweep_extreme + self.active_spread_buffer

                        if self.use_fvg_limit and fvg_bottom > close_now:
                            entry = fvg_bottom
                            stop_dist = sl - entry
                            if self.min_stop_dist <= stop_dist <= self.max_stop_dist:
                                tp = entry - self._compute_net_tp_distance(entry, stop_dist)
                                units = self._calculate_position_units(entry, stop_dist)
                                if units >= 1:
                                    self.pending_order_bar = cur_bar
                                    self.pending_order_session = setup_session
                                    self.long_setup = None
                                    self.stat_orders_placed += 1
                                    self.sell(size=units, limit=entry, sl=sl, tp=tp)
                                    return
                        else:
                            entry = close_now
                            stop_dist = sl - entry
                            if self.min_stop_dist <= stop_dist <= self.max_stop_dist:
                                tp = entry - self._compute_net_tp_distance(entry, stop_dist)
                                units = self._calculate_position_units(entry, stop_dist)
                                if units >= 1:
                                    self.session_traded.add(setup_session)
                                    self.long_setup = None
                                    self.stat_orders_placed += 1
                                    self.sell(size=units, sl=sl, tp=tp)
                                    return


def run_strategy_backtest(
    strategy_cls: type[Strategy],
    strategy_meta: dict,
    df: pd.DataFrame,
    initial_cash: float = 10000.0,
    commission: float = 0.00008,  # ~0.8 pips round-trip spread + broker commission
    margin: float = 1 / 30,
    min_trades: int = 100,
    min_rr: float = 1.85,
    min_pf: float = 1.10,
    max_dd: float = 8.0,          # Strict Prop-Firm Max Drawdown gate (<= 8.0%)
) -> dict:
    if hasattr(strategy_cls, "asset_symbol"):
        strategy_cls.asset_symbol = strategy_meta.get("asset", "EURUSD")
    if hasattr(strategy_cls, "commission_rate"):
        strategy_cls.commission_rate = commission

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
            f"[Funnel - {strategy_meta['asset']} ({strategy_meta['timeframe']})] Days: {strat_inst.stat_days} | "
            f"Sweeps: {strat_inst.stat_sweeps} | "
            f"MSS: {strat_inst.stat_mss} | "
            f"FVG: {strat_inst.stat_fvg} | "
            f"Orders: {strat_inst.stat_orders_placed} | "
            f"Filled: {int(stats_full['# Trades'])} | "
            f"Daily Halts: {getattr(strat_inst, 'stat_daily_halts', 0)}",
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

    is_valid = (
        (total_trades >= min_trades)
        and (oos_return > 0)
        and (avg_rr >= min_rr)
        and (profit_factor >= min_pf)
        and (max_drawdown <= max_dd)
    )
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
