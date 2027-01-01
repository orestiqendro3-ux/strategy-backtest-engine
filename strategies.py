from backtester import SessionSweepFvgStrategy

STRATEGIES = [
    {
        "class": SessionSweepFvgStrategy,
        "period": "5y",
        "params": {
            "rr_ratio": 2.0,
        },
        "meta": {
            "id": "ny-session-sweep-fvg-eurusd-5m",
            "name": "NY Session Liquidity Sweep + MSS + FVG (EURUSD)",
            "source_url": "https://investopedia.com",
            "asset": "EURUSD=X",
            "timeframe": "5m",
            "rules": {
                "indicators": ["1H Swing Bias", "Session Liquidity (PDL/Asia/London)", "5m Internal MSS", "5m FVG"],
                "entry": "Sweep of untaken PDL/Asia/London level during London (02:00-05:00 NY) or NY (08:00-11:30 NY) killzone aligned with 1H bias; 5m MSS within 18 bars + 5m FVG confirmation.",
                "exit": "Fixed 2.0R Take Profit (locked to actual fill price), sweep extreme +/- spread Stop Loss, or Friday 16:00 NY weekend close.",
                "stop_loss": "Below/above sweep extreme +/- spread buffer (min 10 pips, max 40 pips)",
                "take_profit": "Fixed 2.0R (2.0x actual stop distance)",
            },
        },
    },
    {
        "class": SessionSweepFvgStrategy,
        "period": "5y",
        "params": {
            "rr_ratio": 2.0,
        },
        "meta": {
            "id": "ny-session-sweep-fvg-gbpusd-5m",
            "name": "NY Session Liquidity Sweep + MSS + FVG (GBPUSD)",
            "source_url": "https://investopedia.com",
            "asset": "GBPUSD=X",
            "timeframe": "5m",
            "rules": {
                "indicators": ["1H Swing Bias", "Session Liquidity (PDL/Asia/London)", "5m Internal MSS", "5m FVG"],
                "entry": "Sweep of untaken PDL/Asia/London level during London (02:00-05:00 NY) or NY (08:00-11:30 NY) killzone aligned with 1H bias; 5m MSS within 18 bars + 5m FVG confirmation.",
                "exit": "Fixed 2.0R Take Profit (locked to actual fill price), sweep extreme +/- spread Stop Loss, or Friday 16:00 NY weekend close.",
                "stop_loss": "Below/above sweep extreme +/- spread buffer (min 12 pips, max 45 pips)",
                "take_profit": "Fixed 2.0R (2.0x actual stop distance)",
            },
        },
    },
]
