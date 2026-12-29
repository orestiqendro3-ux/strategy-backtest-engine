class SessionSweepFvgStrategy(Strategy):
    """
    NY Session Liquidity Sweep + MSS + FVG Limit Strategy (Long & Short symmetric).
    Requires 5m OHLCV data indexed in America/New_York time.
    """
    risk_pct = 0.01          # 1% account risk per trade
    rr_ratio = 2.0           # 2R target
    spread_buffer = 0.00015  # 1.5 pips buffer (use 0.015 for JPY pairs, 0.25 for XAUUSD)
    mss_window_bars = 6      # Structure shift must occur within 6 candles of sweep
    leverage = 30.0          # Must match 1 / margin passed to Backtest()
    news_timestamps = ()     # Populated via load_news_timestamps()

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
        self.active_setup = None

    def _is_news_blackout(self, ts: pd.Timestamp) -> bool:
        if len(self.news_times) == 0:
            return False
        diffs = np.abs((self.news_times - ts).total_seconds())
        return bool(np.any(diffs <= 900))  # +/- 15 minutes (900 seconds)

    def _cancel_all_orders(self):
        for order in list(self.orders):
            order.cancel()

    def _calculate_position_units(self, entry_price: float, stop_dist: float) -> int:
        if stop_dist <= 0 or entry_price <= 0:
            return 0
        risk_dollars = self.equity * self.risk_pct
        risk_units = risk_dollars / stop_dist

        # Use 70% of max leveraged buying power so Backtesting.py never silently cancels limit orders on fill
        max_notional = self.equity * self.leverage * 0.70
        max_units = max_notional / entry_price

        return int(min(risk_units, max_units))

    def _update_5m_swings(self):
        if len(self.data) < 5:
            return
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
        # IMPORTANT: Do NOT wipe asia_low / asia_high at midnight because Asia runs 20:00 - 00:00!
        if self.current_ny_date != ny_date:
            if self.current_ny_date is not None:
                self.prev_day_low = self.running_day_low
                self.prev_day_high = self.running_day_high
            self.current_ny_date = ny_date
            self.running_day_low = self.data.Low[-1]
            self.running_day_high = self.data.High[-1]

            self.london_low = np.nan
            self.london_high = np.nan

            self.pdl_taken = False
            self.pdh_taken = False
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
        if t >= time(20, 0):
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
        if self.position:
            self.traded_today = True
            return
        if self.orders or self.traded_today:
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
                    "order_placed": False,
                }
            elif self.active_setup and self.active_setup["dir"] == "long":
                if not self.active_setup["mss_confirmed"]:
                    self.active_setup["sweep_extreme"] = min(self.active_setup["sweep_extreme"], low_now)

            if self.active_setup and self.active_setup["dir"] == "long" and not self.active_setup["order_placed"]:
                bars_since_sweep = (len(self.data) - 1) - self.active_setup["sweep_bar"]
                if bars_since_sweep > self.mss_window_bars and not self.active_setup["mss_confirmed"]:
                    self.active_setup = None
                    return

                if self.data.Close[-1] > self.active_setup["mss_level"]:
                    self.active_setup["mss_confirmed"] = True

                if self.active_setup["mss_confirmed"]:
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
                            units = self._calculate_position_units(entry, stop_dist)
                            if units >= 1:
                                self.active_setup["tp"] = tp
                                self.active_setup["order_placed"] = True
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
                    "order_placed": False,
                }
            elif self.active_setup and self.active_setup["dir"] == "short":
                if not self.active_setup["mss_confirmed"]:
                    self.active_setup["sweep_extreme"] = max(self.active_setup["sweep_extreme"], high_now)

            if self.active_setup and self.active_setup["dir"] == "short" and not self.active_setup["order_placed"]:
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
                            units = self._calculate_position_units(entry, stop_dist)
                            if units >= 1:
                                self.active_setup["tp"] = tp
                                self.active_setup["order_placed"] = True
                                self.sell(size=units, limit=entry, sl=sl, tp=tp)
