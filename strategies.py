from backtester import SessionSweepFvgStrategy

STRATEGIES = [
    {
        "class": SessionSweepFvgStrategy,
        "period": "5y",
        "meta": {
            "id": "ny-session-sweep-fvg-eurusd-5m",
            "name": "NY Session Liquidity Sweep + MSS + FVG (EURUSD)",
            "source_url": "https://investopedia.com",
            "asset": "EURUSD=X",
            "timeframe": "5m",
            "rules": {
                "indicators": ["Session Liquidity (PDL/Asia/London)", "5m Internal MSS", "5m FVG / 50% EQ"],
                "entry": "Sweep of untaken PDL/Asia/London level between 08:00-11:30 NY; 5m MSS within 16 bars; buy/sell limit at FVG or 50% impulse equilibrium (expires 14:00 NY).",
                "exit": "2R Take Profit, sweep extreme +/- spread Stop Loss, or Friday 16:00 NY weekend close.",
                "stop_loss": "Below/above sweep extreme + spread buffer",
                "take_profit": "2R (twice stop distance)",
            },
        },
    },
    {
        "class": SessionSweepFvgStrategy,
        "period": "5y",
        "meta": {
            "id": "ny-session-sweep-fvg-gbpusd-5m",
            "name": "NY Session Liquidity Sweep + MSS + FVG (GBPUSD)",
            "source_url": "https://investopedia.com",
            "asset": "GBPUSD=X",
            "timeframe": "5m",
            "rules": {
                "indicators": ["Session Liquidity (PDL/Asia/London)", "5m Internal MSS", "5m FVG / 50% EQ"],
                "entry": "Sweep of untaken PDL/Asia/London level between 08:00-11:30 NY; 5m MSS within 16 bars; buy/sell limit at FVG or 50% impulse equilibrium (expires 14:00 NY).",
                "exit": "2R Take Profit, sweep extreme +/- spread Stop Loss, or Friday 16:00 NY weekend close.",
                "stop_loss": "Below/above sweep extreme + spread buffer",
                "take_profit": "2R (twice stop distance)",
            },
        },
    },
]
