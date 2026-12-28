import json
import os
from datetime import datetime, timezone
from strategies import STRATEGIES
from backtester import run_backtest  # Uses your existing backtester function


OUTPUT_PATH = "data/strategies.json"

# Quality filters so only statistically meaningful strategies reach EdgeDesk
MIN_TRADES = 100
MIN_PROFIT_FACTOR = 1.2


def main():
    os.makedirs("data", exist_ok=True)
    passing_strategies = []

    print(f"Starting backtest run for {len(STRATEGIES)} strategies...")

    for item in STRATEGIES:
        name = item["name"]
        print(f"Testing: {name} on {item['symbol']} ({item['timeframe']})...")

        try:
            # Calls your existing backtester.py
            metrics = run_backtest(
                strategy_cls=item["class"],
                symbol=item["symbol"],
                interval=item["timeframe"],
                period=item["period"],
            )

            if not metrics:
                print(f" -> Skipped {name}: No data or metrics returned.")
                continue

            # Apply statistical quality gates
            trades = metrics.get("total_trades", 0)
            profit_factor = metrics.get("profit_factor", 0)

            if trades >= MIN_TRADES and profit_factor >= MIN_PROFIT_FACTOR:
                passing_strategies.append({
                    "name": name,
                    "symbol": item["symbol"],
                    "timeframe": item["timeframe"],
                    "metrics": metrics,
                    "last_tested": datetime.now(timezone.utc).isoformat(),
                })
                print(f" -> PASSED ({trades} trades, PF: {profit_factor})")
            else:
                print(f" -> FILTERED OUT ({trades} trades, PF: {profit_factor})")

        except Exception as e:
            print(f" -> ERROR testing {name}: {e}")

    # Save results to data/strategies.json for EdgeDesk
    with open(OUTPUT_PATH, "w", encoding="utf-8") as f:
        json.dump({"strategies": passing_strategies}, f, indent=2)

    print(f"Done. Saved {len(passing_strategies)} passing strategies to {OUTPUT_PATH}.")


if __name__ == "__main__":
    main()
