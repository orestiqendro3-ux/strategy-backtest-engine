from backtester import SessionSweepFvgStrategy

STRATEGIES = [
    {
        "class": SessionSweepFvgStrategy,
        "period": "5y",
        "params": {
            "rr_ratio": 2.0,
            "use_fvg_limit": True,
            "mss_window_mins": 90,
            "limit_expiry_mins": 90,
        },
        "meta": {
            "id": "ny-session-sweep-fvg-eurusd-15m",
            "name": "Session Liquidity Sweep + MSS + FVG Limit (EURUSD 15m)",
            "source_url": "https://investopedia.com",
            "asset": "EURUSD=X",
            "timeframe": "15m",
            "rules": {
                "indicators": ["1H Swing Bias", "Session Liquidity (PDL/Asia/London)", "15m Internal MSS", "15m FVG"],
                "entry": "Sweep of untaken PDL/Asia/London level during London (02:00-05:00 NY) or NY (08:00-11:30 NY) killzone aligned with 1H bias; 15m MSS within 90 mins + FVG retracement limit order (90-min expiry).",
                "exit": "Fixed 2.0R Take Profit (locked to actual fill price), sweep extreme +/- spread Stop Loss, or Friday 16:00 NY weekend close.",
                "stop_loss": "Below/above sweep extreme +/- spread buffer (min 7 pips, max 60 pips)",
                "take_profit": "Fixed 2.0R (2.0x actual stop distance)",
            },
        },
    },
    {
        "class": SessionSweepFvgStrategy,
        "period": "5y",
        "params": {
            "rr_ratio": 2.0,
            "use_fvg_limit": True,
            "mss_window_mins": 90,
            "limit_expiry_mins": 90,
        },
        "meta": {
            "id": "ny-session-sweep-fvg-eurusd-30m",
            "name": "Session Liquidity Sweep + MSS + FVG Limit (EURUSD 30m)",
            "source_url": "https://investopedia.com",
            "asset": "EURUSD=X",
            "timeframe": "30m",
            "rules": {
                "indicators": ["1H Swing Bias", "Session Liquidity (PDL/Asia/London)", "30m Internal MSS", "30m FVG"],
                "entry": "Sweep of untaken PDL/Asia/London level during London (02:00-05:00 NY) or NY (08:00-11:30 NY) killzone aligned with 1H bias; 30m MSS within 90 mins + FVG retracement limit order (90-min expiry).",
                "exit": "Fixed 2.0R Take Profit (locked to actual fill price), sweep extreme +/- spread Stop Loss, or Friday 16:00 NY weekend close.",
                "stop_loss": "Below/above sweep extreme +/- spread buffer (min 7 pips, max 60 pips)",
                "take_profit": "Fixed 2.0R (2.0x actual stop distance)",
            },
        },
    },
    {
        "class": SessionSweepFvgStrategy,
        "period": "5y",
        "params": {
            "rr_ratio": 2.0,
            "use_fvg_limit": True,
            "mss_window_mins": 90,
            "limit_expiry_mins": 90,
        },
        "meta": {
            "id": "ny-session-sweep-fvg-gbpusd-15m",
            "name": "Session Liquidity Sweep + MSS + FVG Limit (GBPUSD 15m)",
            "source_url": "https://investopedia.com",
            "asset": "GBPUSD=X",
            "timeframe": "15m",
            "rules": {
                "indicators": ["1H Swing Bias", "Session Liquidity (PDL/Asia/London)", "15m Internal MSS", "15m FVG"],
                "entry": "Sweep of untaken PDL/Asia/London level during London (02:00-05:00 NY) or NY (08:00-11:30 NY) killzone aligned with 1H bias; 15m MSS within 90 mins + FVG retracement limit order (90-min expiry).",
                "exit": "Fixed 2.0R Take Profit (locked to actual fill price), sweep extreme +/- spread Stop Loss, or Friday 16:00 NY weekend close.",
                "stop_loss": "Below/above sweep extreme +/- spread buffer (min 8 pips, max 67.5 pips)",
                "take_profit": "Fixed 2.0R (2.0x actual stop distance)",
            },
        },
    },
    {
        "class": SessionSweepFvgStrategy,
        "period": "5y",
        "params": {
            "rr_ratio": 2.0,
            "use_fvg_limit": True,
            "mss_window_mins": 90,
            "limit_expiry_mins": 90,
        },
        "meta": {
            "id": "ny-session-sweep-fvg-gbpusd-30m",
            "name": "Session Liquidity Sweep + MSS + FVG Limit (GBPUSD 30m)",
            "source_url": "https://investopedia.com",
            "asset": "GBPUSD=X",
            "timeframe": "30m",
            "rules": {
                "indicators": ["1H Swing Bias", "Session Liquidity (PDL/Asia/London)", "30m Internal MSS", "30m FVG"],
                "entry": "Sweep of untaken PDL/Asia/London level during London (02:00-05:00 NY) or NY (08:00-11:30 NY) killzone aligned with 1H bias; 30m MSS within 90 mins + FVG retracement limit order (90-min expiry).",
                "exit": "Fixed 2.0R Take Profit (locked to actual fill price), sweep extreme +/- spread Stop Loss, or Friday 16:00 NY weekend close.",
                "stop_loss": "Below/above sweep extreme +/- spread buffer (min 8 pips, max 67.5 pips)",
                "take_profit": "Fixed 2.0R (2.0x actual stop distance)",
            },
        },
    },
]
