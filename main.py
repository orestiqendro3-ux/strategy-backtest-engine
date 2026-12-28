from strategies import STRATEGIES
from backtester import fetch_ohlcv, run_strategy_backtest, save_strategy_result


OUTPUT_PATH = "data/strategies.json"


def main():
    print(f"Starting backtest run for {len(STRATEGIES)} strategies...\n")

    for entry in STRATEGIES:
        strategy_cls = entry["class"]
        meta = entry["meta"]
        period = entry.get("period", "2y")

        print(f"--- Testing: {meta['name']} ({meta['asset']} | {meta['timeframe']}) ---")

        try:
            df = fetch_ohlcv(
                symbol=meta["asset"],
                timeframe=meta["timeframe"],
                period=period,
            )

            result = run_strategy_backtest(
                strategy_cls=strategy_cls,
                strategy_meta=meta,
                df=df,
            )

            save_strategy_result(result, output_path=OUTPUT_PATH)

            metrics = result["metrics"]
            print(
                f"    Trades: {metrics['total_trades']} | "
                f"OOS Return: {metrics['out_of_sample_return_pct']}% | "
                f"PF: {metrics['profit_factor']}\n"
            )

        except Exception as e:
            print(f"[Error] Failed testing {meta['name']}: {e}\n")

    print("All strategies processed.")


if __name__ == "__main__":
    main()
