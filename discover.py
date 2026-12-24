import json
import re
import sys
import anthropic

STRATEGY_SCHEMA = {
    "type": "object",
    "properties": {
        "strategies": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "id": {"type": "string"},
                    "name": {"type": "string"},
                    "source_url": {"type": "string"},
                    "asset": {"type": "string"},
                    "timeframe": {"type": "string"},
                    "rules": {
                        "type": "object",
                        "properties": {
                            "indicators": {"type": "array", "items": {"type": "string"}},
                            "entry": {"type": "string"},
                            "exit": {"type": "string"},
                            "stop_loss": {"type": "string"},
                            "take_profit": {"type": "string"},
                        },
                        "required": ["indicators", "entry", "exit", "stop_loss", "take_profit"],
                        "additionalProperties": False,
                    },
                },
                "required": ["id", "name", "source_url", "asset", "timeframe", "rules"],
                "additionalProperties": False,
            },
        }
    },
    "required": ["strategies"],
    "additionalProperties": False,
}


def discover_strategies(topic: str, count: int = 3, existing_ids: set[str] | None = None) -> list[dict]:
    """Searches the web via Claude Haiku and extracts structured trading rules."""
    client = anthropic.Anthropic()
    existing_ids = existing_ids or set()

    prompt = (
        f"Search the web for {count} distinct, rule-based quantitative trading strategies related to: {topic}. "
        "Each strategy must have clear, objective technical indicator entry and exit rules that can be coded in Python "
        "(avoid discretionary chart patterns or news trading). "
        "Use valid yfinance ticker symbols for 'asset' (e.g., 'SPY', 'EURUSD=X', 'BTC-USD') and standard intervals "
        "('1h' or '1d'). Ensure 'source_url' is the real URL where you found the strategy."
    )

    try:
        response = client.messages.create(
            model="claude-haiku-4-5-20251001",
            max_tokens=2048,
            messages=[{"role": "user", "content": prompt}],
            tools=[
                {
                    "type": "web_search_20250305",
                    "name": "web_search",
                    "max_uses": 2,
                }
            ],
            output_config={
                "format": {
                    "type": "json_schema",
                    "schema": STRATEGY_SCHEMA,
                }
            },
        )
    except anthropic.BadRequestError as e:
        if "usage limits" in str(e).lower():
            print("Workspace spend limit reached during discovery. Exiting cleanly.")
            sys.exit(0)
        raise

    raw_json = next(block.text for block in response.content if block.type == "text")
    extracted = json.loads(raw_json).get("strategies", [])

    cleaned = []
    for item in extracted:
        slug = re.sub(r"[^a-z0-9]+", "-", f"{item['name']}-{item['asset']}-{item['timeframe']}".lower()).strip("-")
        if slug not in existing_ids:
            item["id"] = slug
            cleaned.append(item)

    return cleaned


if __name__ == "__main__":
    results = discover_strategies(topic="mean reversion RSI or Bollinger Bands swing trading", count=2)
    print(json.dumps(results, indent=2))
