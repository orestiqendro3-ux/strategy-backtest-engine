from backtester import SessionSweepFvgStrategy

STRATEGIES = [
    {
        "class": SessionSweepFvgStrategy,
        "period": "5y",
        "meta": {
            "id": "ny-session-sweep-fvg-5m",
            "name": "NY Session Liquidity Sweep + MSS + FVG (1H/5m)",
            "source_url": "https://investopedia.com",
            "asset": "EURUSD=X",
            "timeframe": "5m",
            "rules": {
                "indicators": ["1H Fractal Swing Bias", "Session Liquidity (PDL/Asia/London)", "5m FVG"],
                "entry": "1H bias aligned; sweep of untaken PDL/Asia/London level between 08:30-11:00 NY; 5m MSS within 6 bars; buy/sell limit at lowest/highest FVG.",
                "exit": "2R Take Profit, sweep extreme +/- spread Stop Loss, or forced close at 16:00 NY.",
                "stop_loss": "Below/above sweep extreme + spread buffer",
                "take_profit": "2R (twice stop distance)",
            },
        },
    },
]
