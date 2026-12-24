import re
import sys
import anthropic
from backtesting import Strategy


def _strip_code_fences(text: str) -> str:
    """Removes markdown ```python ... ``` wrappers if present."""
    match = re.search(r"```(?:python)?\s*(.*?)```", text, re.DOTALL)
    return match.group(1).strip() if match else text.strip()


def build_and_run_strategy(strategy_meta: dict, df, backtest_fn, max_retries: int = 2) -> dict | None:
    """
    Uses Claude Sonnet to generate a Backtesting.py Strategy subclass from extracted rules,
    runs it via backtest_fn, and self-heals on syntax/runtime errors.
    """
    client = anthropic.Anthropic()

    base_prompt = f"""Write a complete, standalone Python module defining a `GeneratedStrategy` class that inherits from `backtesting.Strategy`.

Strategy Metadata & Rules:
- Name: {strategy_meta['name']}
- Asset: {strategy_meta['asset']}
- Timeframe: {strategy_meta['timeframe']}
- Indicators: {strategy_meta['rules']['indicators']}
- Entry Rule: {strategy_meta['rules']['entry']}
- Exit Rule: {strategy_meta['rules']['exit']}
- Stop Loss: {strategy_meta['rules']['stop_loss']}
- Take Profit: {strategy_meta['rules']['take_profit']}

Strict Coding Rules:
1. Import only standard libraries, `numpy as np`, `pandas as pd`, `from backtesting import Strategy`, and `from backtesting.lib import crossover`. Do NOT import `talib` or `pandas_ta`.
2. Compute all technical indicators (RSI, EMA, SMA, ATR, Bollinger Bands, MACD, etc.) cleanly using `pandas` or `numpy` helper functions wrapped inside `self.I(...)` in `init()`.
3. Never use future data (no negative shifts like `.shift(-1)`).
4. In `next()`, check `if len(self.data.Close) < 50: return` before accessing indicator values to prevent index errors on early bars.
5. Ensure stop-loss and take-profit prices passed to `self.buy(sl=..., tp=...)` or `self.sell(sl=..., tp=...)` strictly satisfy `sl < current_price < tp` for long orders and `tp < current_price < sl` for short orders (or manage exits dynamically in `next()`).
6. Name the class `GeneratedStrategy`. Return ONLY valid Python code with no explanations."""

    messages = [{"role": "user", "content": base_prompt}]

    for attempt in range(max_retries + 1):
        try:
            response = client.messages.create(
                model="claude-sonnet-4-6",
                max_tokens=2048,
                messages=messages,
            )
        except anthropic.BadRequestError as e:
            if "usage limits" in str(e).lower():
                print("Workspace spend limit reached during code generation. Exiting cleanly.")
                sys.exit(0)
            raise

        raw_text = next(block.text for block in response.content if block.type == "text")
        code_str = _strip_code_fences(raw_text)

        try:
            namespace = {}
            exec(code_str, namespace)
            strategy_cls = namespace.get("GeneratedStrategy")

            if strategy_cls is None or not issubclass(strategy_cls, Strategy):
                raise ValueError("Generated code did not define a valid `GeneratedStrategy` subclass.")

            return backtest_fn(strategy_cls, strategy_meta, df)

        except Exception as err:
            print(f"  [Attempt {attempt + 1}/{max_retries + 1} failed for '{strategy_meta['name']}']: {err}")
            if attempt == max_retries:
                print(f"  [Skipped] Max retries reached for '{strategy_meta['name']}'.")
                return None

            messages.append({"role": "assistant", "content": code_str})
            messages.append(
                {
                    "role": "user",
                    "content": (
                        f"Your code raised the following error during execution:\n{type(err).__name__}: {err}\n\n"
                        "Fix the bug and return ONLY the complete corrected Python code."
                    ),
                }
            )
