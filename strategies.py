from backtester import SessionSweepFvgStrategy

STRATEGIES = [
    {
        "class": SessionSweepFvgStrategy,
        "period": "5y",
        "params": {
            "rr_ratio": 2.05,
            "use_fvg_limit": False,
            "mss_window_mins": 180,
            "allow_pd_counter_bias": True,
            "no_friday_entries": True,
        },
        "meta": {
            "id": "ny-session-sweep-fvg-eurusd-15m",
            "name": "Session Liquidity Sweep + MSS + FVG (EURUSD 15m)",
            "source_url": "https://investopedia.com",
            "asset": "EURUSD=X",
            "timeframe": "15m",
            "rules": {
                "indicators": ["1H Swing Bias", "Session Liquidity (PDL/Asia/London)", "15m Internal MSS", "15m FVG"],
                "entry": "Mon-Thu London (02:00-05:00 NY) or NY (08:00-11:30 NY) sweep of untaken PDL/Asia/London liquidity (PDH/PDL allowed counter-1H bias); 15m MSS within 180 mins + FVG confirmation close entry.",
                "exit": "Net 2.0R Take Profit (commission-adjusted & locked to actual fill price) or sweep extreme +/- spread Stop Loss.",
                "stop_loss": "Below/above sweep extreme +/- spread buffer (min 7 pips, max 64 pips)",
                "take_profit": "Fixed Net 2.0R (commission-compensated)",
            },
        },
    },
    {
        "class": SessionSweepFvgStrategy,
        "period": "5y",
        "params": {
            "rr_ratio": 2.05,
            "use_fvg_limit": False,
            "mss_window_mins": 180,
            "allow_pd_counter_bias": True,
            "no_friday_entries": True,
        },
        "meta": {
            "id": "ny-session-sweep-fvg-eurusd-30m",
            "name": "Session Liquidity Sweep + MSS + FVG (EURUSD 30m)",
            "source_url": "https://investopedia.com",
            "asset": "EURUSD=X",
            "timeframe": "30m",
            "rules": {
                "indicators": ["1H Swing Bias", "Session Liquidity (PDL/Asia/London)", "30m Internal MSS", "30m FVG"],
                "entry": "Mon-Thu London (02:00-05:00 NY) or NY (08:00-11:30 NY) sweep of untaken PDL/Asia/London liquidity (PDH/PDL allowed counter-1H bias); 30m MSS within 180 mins + FVG confirmation close entry.",
                "exit": "Net 2.0R Take Profit (commission-adjusted & locked to actual fill price) or sweep extreme +/- spread Stop Loss.",
                "stop_loss": "Below/above sweep extreme +/- spread buffer (min 7 pips, max 64 pips)",
                "take_profit": "Fixed Net 2.0R (commission-compensated)",
            },
        },
    },
    {
        "class": SessionSweepFvgStrategy,
        "period": "5y",
        "params": {
            "rr_ratio": 2.05,
            "use_fvg_limit": False,
            "mss_window_mins": 180,
            "allow_pd_counter_bias": True,
            "no_friday_entries": True,
        },
        "meta": {
            "id": "ny-session-sweep-fvg-gbpusd-15m",
            "name": "Session Liquidity Sweep + MSS + FVG (GBPUSD 15m)",
            "source_url": "https://investopedia.com",
            "asset": "GBPUSD=X",
            "timeframe": "15m",
            "rules": {
                "indicators": ["1H Swing Bias", "Session Liquidity (PDL/Asia/London)", "15m Internal MSS", "15m FVG"],
                "entry": "Mon-Thu London (02:00-05:00 NY) or NY (08:00-11:30 NY) sweep of untaken PDL/Asia/London liquidity (PDH/PDL allowed counter-1H bias); 15m MSS within 180 mins + FVG confirmation close entry.",
                "exit": "Net 2.0R Take Profit (commission-adjusted & locked to actual fill price) or sweep extreme +/- spread Stop Loss.",
                "stop_loss": "Below/above sweep extreme +/- spread buffer (min 8 pips, max 72 pips)",
                "take_profit": "Fixed Net 2.0R (commission-compensated)",
            },
        },
    },
    {
        "class": SessionSweepFvgStrategy,
        "period": "5y",
        "params": {
            "rr_ratio": 2.05,
            "use_fvg_limit": False,
            "mss_window_mins": 180,
            "allow_pd_counter_bias": True,
            "no_friday_entries": True,
        },
        "meta": {
            "id": "ny-session-sweep-fvg-gbpusd-30m",
            "name": "Session Liquidity Sweep + MSS + FVG (GBPUSD 30m)",
            "source_url": "https://investopedia.com",
            "asset": "GBPUSD=X",
            "timeframe": "30m",
            "rules": {
                "indicators": ["1H Swing Bias", "Session Liquidity (PDL/Asia/London)", "30m Internal MSS", "30m FVG"],
                "entry": "Mon-Thu London (02:00-05:00 NY) or NY (08:00-11:30 NY) sweep of untaken PDL/Asia/London liquidity (PDH/PDL allowed counter-1H bias); 30m MSS within 180 mins + FVG confirmation close entry.",
                "exit": "Net 2.0R Take Profit (commission-adjusted & locked to actual fill price) or sweep extreme +/- spread Stop Loss.",
                "stop_loss": "Below/above sweep extreme +/- spread buffer (min 8 pips, max 72 pips)",
                "take_profit": "Fixed Net 2.0R (commission-compensated)",
            },
        },
    },
]
