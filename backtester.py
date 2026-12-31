class SessionSweepFvgStrategy(Strategy):
    risk_pct = 0.0025  # 0.25% risk per trade
    rr_ratio = 2.0
    spread_buffer = 0.00015
    mss_window_bars = 18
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
            self.min_stop_dist = 0.0009  # 9 pips minimum stop
            self.max_stop_dist = 0.0045
            self.max_mss_dist = 0.0018
        elif "JPY" in clean_sym:
            self.active_spread_buffer = 0.020
            self.min_stop_dist = 0.09
            self.max_stop_dist = 0.45
            self.max_mss_dist = 0.18
        else:
            self.active_spread_buffer = self.spread_buffer
            self.min_stop_dist = 0.0007  # 7 pips minimum stop to protect realized R:R
            self.max_stop_dist = 0.0040  # 40 pips max stop
            self.max_mss_dist = 0.0014  # 14 pips max distance to MSS level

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

        self.last_5m_swing_high = np.nan
        self.last_5m_swing_low = np.nan

        self.session_traded = set()
        self.long_setup = None
        self.short_setup = None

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

    def _get_active_session(self, t: time) -> str | None:
        # London Killzone (02:00-05:00 NY / 08:00-11:00 CET) & NY Killzone (08:00-11:30 NY / 14:00-17:30 CET)
        if time(2, 0) <= t < time(5, 0):
            return "london"
        if time(8, 0) <= t < time(11, 30):
            return "ny"
        return None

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

            self.pdl_taken = False
            self.pdh_taken = False
            self.london_low_taken = False
            self.london_high_taken = False
            self.asia_started_today = False

            self.session_traded = set()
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

        # Track London Session range while building
        if time(2, 0) <= t < time(5, 0):
            self.london_low = np.nanmin([self.london_low, self.data.Low[-1]])
            self.london_high = np.nanmax([self.london_high, self.data.High[-1]])

        # Force close open positions on Friday at 16:00 NY
        if ts.weekday() == 4 and t >= time(16, 0):
            self._cancel_all_orders()
            if self.position:
                self.position.close()
            self._reset_setups()
            return

        if self._is_news_blackout(ts):
            if self.orders:
                self._cancel_all_orders()
            return

        active_sess = self._get_active_session(t)

        if self.position:
            if active_sess:
                self.session_traded.add(active_sess)
            return
        if self.orders:
            return
        if active_sess and active_sess in self.session_traded:
            return

        # Skip late Friday entries so trades don't get cut short at 16:00 NY
        if ts.weekday() == 4 and t >= time(11, 0):
            return

        low_now = self.data.Low[-1]
        high_now = self.data.High[-1]
        htf_bias = self.bias_1h[-1]

        # --- BULLISH SETUP ---
        if active_sess is not None and htf_bias != -1:
            swept_low = False
            if not self.pdl_taken and not np.isnan(self.prev_day_low) and low_now < self.prev_day_low:
                self.pdl_taken = True
                swept_low = True
            if not self.asia_low_taken and not np.isnan(self.asia_low) and low_now < self.asia_low:
                self.asia_low_taken = True
                swept_low = True
            if active_sess == "ny" and not self.london_low_taken and not np.isnan(self.london_low) and low_now < self.london_low:
                self.london_low_taken = True
                swept_low = True

            if swept_low and len(self.data) >= 5:
                recent_high = float(np.max(self.data.High[-5:-1]))
                mss_target = self.last_5m_swing_high
                if np.isnan(mss_target) or (mss_target - low_now) > self.max_mss_dist:
                    mss_target = recent_high

                self.stat_sweeps += 1
                self.long_setup = {
                    "dir": "long",
                    "session": active_sess,
                    "sweep_bar": len(self.data) - 1,
                    "sweep_extreme": low_now,
                    "mss_level": mss_target,
                    "mss_confirmed": False,
                    "order_placed": False,
                }
            elif self.long_setup and not self.long_setup["mss_confirmed"]:
                if low_now < self.long_setup["sweep_extreme"]:
                    self.long_setup["sweep_extreme"] = low_now
                    self.long_setup["sweep_bar"] = len(self.data) - 1
                    recent_high = float(np.max(self.data.High[-5:-1]))
                    mss_target = self.last_5m_swing_high
                    if np.isnan(mss_target) or (mss_target - low_now) > self.max_mss_dist:
                        mss_target = recent_high
                    self.long_setup["mss_level"] = mss_target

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
                    has_fvg = False

                    for b in range(start_bar, end_bar - 1):
                        if self.data.High[b] < self.data.Low[b + 2]:
                            has_fvg = True
                            break

                    if has_fvg:
                        self.stat_fvg += 1
                        entry = self.data.Close[-1]
                        sl = self.long_setup["sweep_extreme"] - self.active_spread_buffer
                        stop_dist = entry - sl
                        if self.min_stop_dist <= stop_dist <= self.max_stop_dist:
                            tp = entry + (self.rr_ratio * stop_dist)
                            units = self._calculate_position_units(entry, stop_dist)
                            if units >= 1:
                                self.long_setup["tp"] = tp
                                self.long_setup["order_placed"] = True
                                self.session_traded.add(self.long_setup["session"])
                                self.short_setup = None
                                self.stat_orders_placed += 1
                                self.buy(size=units, sl=sl, tp=tp)
                                return

        # --- BEARISH SETUP ---
        if active_sess is not None and htf_bias != 1:
            swept_high = False
            if not self.pdh_taken and not np.isnan(self.prev_day_high) and high_now > self.prev_day_high:
                self.pdh_taken = True
                swept_high = True
            if not self.asia_high_taken and not np.isnan(self.asia_high) and high_now > self.asia_high:
                self.asia_high_taken = True
                swept_high = True
            if active_sess == "ny" and not self.london_high_taken and not np.isnan(self.london_high) and high_now > self.london_high:
                self.london_high_taken = True
                swept_high = True

            if swept_high and len(self.data) >= 5:
                recent_low = float(np.min(self.data.Low[-5:-1]))
                mss_target = self.last_5m_swing_low
                if np.isnan(mss_target) or (high_now - mss_target) > self.max_mss_dist:
                    mss_target = recent_low

                self.stat_sweeps += 1
                self.short_setup = {
                    "dir": "short",
                    "session": active_sess,
                    "sweep_bar": len(self.data) - 1,
                    "sweep_extreme": high_now,
                    "mss_level": mss_target,
                    "mss_confirmed": False,
                    "order_placed": False,
                }
            elif self.short_setup and not self.short_setup["mss_confirmed"]:
                if high_now > self.short_setup["sweep_extreme"]:
                    self.short_setup["sweep_extreme"] = high_now
                    self.short_setup["sweep_bar"] = len(self.data) - 1
                    recent_low = float(np.min(self.data.Low[-5:-1]))
                    mss_target = self.last_5m_swing_low
                    if np.isnan(mss_target) or (high_now - mss_target) > self.max_mss_dist:
                        mss_target = recent_low
                    self.short_setup["mss_level"] = mss_target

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
                    has_fvg = False

                    for b in range(start_bar, end_bar - 1):
                        if self.data.Low[b] > self.data.High[b + 2]:
                            has_fvg = True
                            break

                    if has_fvg:
                        self.stat_fvg += 1
                        entry = self.data.Close[-1]
                        sl = self.short_setup["sweep_extreme"] + self.active_spread_buffer
                        stop_dist = sl - entry
                        if self.min_stop_dist <= stop_dist <= self.max_stop_dist:
                            tp = entry - (self.rr_ratio * stop_dist)
                            units = self._calculate_position_units(entry, stop_dist)
                            if units >= 1:
                                self.short_setup["tp"] = tp
                                self.short_setup["order_placed"] = True
                                self.session_traded.add(self.short_setup["session"])
                                self.long_setup = None
                                self.stat_orders_placed += 1
                                self.sell(size=units, sl=sl, tp=tp)
                                return
