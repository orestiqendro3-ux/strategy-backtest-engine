import json
import os
from datetime import datetime, timezone
from pathlib import Path
from backtester import fetch_ohlcv, run_strategy_backtest, save_strategy_result
from coder import build_and_run_strategy
from discover import discover_strategies

OUTPUT_FILE = "data/strategies.json"

SEARCH_TOPICS = [
    "RSI mean reversion swing trading strategy rules",
    "Bollinger Bands breakout or mean reversion strategy",
    "EMA crossover trend following strategy with ATR stop loss",
    "MACD divergence or histogram momentum trading strategy",
]


def load_existing_ids(filepath: str) -> set[str]:
    path = Path(filepath)
    if not path.exists():
        return set()
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)
    return {s["id"] for s in data.get("strategies", [])}


def run_pipeline(topic: str, strategies_per_run: int = 3) -> None:
    existing_ids = load_existing_ids(OUTPUT_FILE)
    print(f"Loaded {len(existing_ids)} existing strategy IDs.")

    print(f"Discovering up to {strategies_per_run} new strategies for topic: '{topic}'...")
    candidates = discover_strategies(topic=topic, count=strategies_per_run, existing_ids=existing_ids)

    if not candidates:
        print("No new unique strategies discovered in this run.")
        return

    for meta in candidates:
        print(f"\nProcessing: {meta['name']} ({meta['asset']} | {meta['timeframe']})")
        try:
            period = "2y" if meta["timeframe"] in ("1h", "60m", "15m", "30m") else "5y"
            df = fetch_ohlcv(symbol=meta["asset"], timeframe=meta["timeframe"], period=period)
        except Exception as e:
            print(f"  [Data Error] Could not fetch data for {meta['asset']}: {e}")
            continue

        result = build_and_run_strategy(
            strategy_meta=meta,
            df=df,
            backtest_fn=run_strategy_backtest,
            max_retries=2,
        )

        if result:
            save_strategy_result(result, output_path=OUTPUT_FILE)


if __name__ == "__main__":
    day_index = datetime.now(timezone.utc).timetuple().tm_yday % len(SEARCH_TOPICS)
    selected_topic = os.getenv("SEARCH_TOPIC") or SEARCH_TOPICS[day_index]
    batch_size = int(os.getenv("STRATEGIES_PER_RUN", "3"))
    run_pipeline(topic=selected_topic, strategies_per_run=batch_size)
