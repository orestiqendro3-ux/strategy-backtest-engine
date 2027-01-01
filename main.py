import json
from pathlib import Path
from strategies import STRATEGIES
from backtester import (
    fetch_ohlcv,
    load_news_timestamps,
    run_strategy_backtest,
    save_strategy_result,
)

OUTPUT_PATH = "data/strategies.json"
REPORT_PATH = "RESULTS.md"


def generate_markdown_report(json_path: str = OUTPUT_PATH, md_path: str = REPORT_PATH) -> None:
    """Reads data/strategies.json and writes a human-readable RESULTS.md report."""
    path = Path(json_path)
    if not path.exists():
        return

    with open(path, "r", encoding="utf-8") as f:
        payload = json.load(f)

    strategies = payload.get("strategies", [])
    last_updated = payload.get("last_updated", "N/A")

    lines = [
        "# Backtest Results",
        f"**Last Updated:** `{last_updated}`\n",
        "## Summary Table",
        "| Strategy | Asset | TF | Time Span | Status | Trades | Win Rate | Profit Factor | Net Return | OOS Return | Max DD | Sharpe | Avg R:R |",
        "| :--- | :--- | :--- | :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |",
    ]

    for s in strategies:
        m = s["metrics"]
        time_span = m.get("time_span", s.get("time_span", "N/A"))
        status_badge = "✅ VALIDATED" if s["status"] == "validated" else "❌ REJECTED"
        lines.append(
            f"| **{s['name']}** | `{s['asset']}` | {s['timeframe']} | {time_span} | {status_badge} | "
            f"{m['total_trades']} | {m['win_rate_pct']}% | {m['profit_factor']} | "
            f"{m['net_return_pct']}% | {m['out_of_sample_return_pct']}% | "
            f"{m['max_drawdown_pct']}% | {m['sharpe_ratio']} | {m['avg_rr']} |"
        )

    lines.append("\n## Strategy Rules & Details")
    for s in strategies:
        m = s["metrics"]
        time_span = m.get("time_span", s.get("time_span", "N/A"))
        rules = s.get("rules", {})
        lines.extend([
            f"### {s['name']} (`{s['asset']}` · {s['timeframe']})",
            f"- **Status:** `{s['status'].upper()}`",
            f"- **Time Span:** {time_span}",
            f"- **Indicators:** {', '.join(rules.get('indicators', []))}",
            f"- **Entry:** {rules.get('entry', 'N/A')}",
            f"- **Exit:** {rules.get('exit', 'N/A')}",
            f"- **Stop Loss:** {rules.get('stop_loss', 'N/A')}",
            f"- **Take Profit:** {rules.get('take_profit', 'N/A')}\n",
        ])

    with open(md_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))

    print(f"[Saved] Formatted report -> {md_path}")


def main():
    print(f"Starting backtest run for {len(STRATEGIES)} strategies...\n")

    for entry in STRATEGIES:
        strategy_cls = entry["class"]
        meta = entry["meta"]
        period = entry.get("period", "5y")
        params = entry.get("params", {})

        print(f"--- Testing: {meta['name']} ({meta['asset']} | {meta['timeframe']}) ---")

        try:
            df = fetch_ohlcv(
                symbol=meta["asset"],
                timeframe=meta["timeframe"],
                period=period,
            )

            # Apply strategy-specific parameters from strategies.py
            for param_key, param_val in params.items():
                if hasattr(strategy_cls, param_key):
                    setattr(strategy_cls, param_key, param_val)

            # Attach high-impact news dates if the strategy supports news filtering
            if hasattr(strategy_cls, "news_timestamps"):
                strategy_cls.news_timestamps = load_news_timestamps(meta["asset"])

            result = run_strategy_backtest(
                strategy_cls=strategy_cls,
                strategy_meta=meta,
                df=df,
            )

            save_strategy_result(result, output_path=OUTPUT_PATH)

            metrics = result["metrics"]
            print(
                f"    Span: {metrics.get('time_span', 'N/A')} | "
                f"Trades: {metrics['total_trades']} | "
                f"Win Rate: {metrics['win_rate_pct']}% | "
                f"Avg R:R: {metrics['avg_rr']} | "
                f"OOS Return: {metrics['out_of_sample_return_pct']}% | "
                f"PF: {metrics['profit_factor']}\n"
            )

        except Exception as e:
            print(f"[Error] Failed testing {meta['name']}: {e}\n")

    # Remove old strategies no longer present in STRATEGIES
    active_ids = {entry["meta"]["id"] for entry in STRATEGIES}
    if Path(OUTPUT_PATH).exists():
        with open(OUTPUT_PATH, "r", encoding="utf-8") as f:
            payload = json.load(f)
        payload["strategies"] = [
            s for s in payload.get("strategies", []) if s["id"] in active_ids
        ]
        with open(OUTPUT_PATH, "w", encoding="utf-8") as f:
            json.dump(payload, f, indent=2)

    generate_markdown_report(OUTPUT_PATH, REPORT_PATH)
    print("All strategies processed.")


if __name__ == "__main__":
    main()
