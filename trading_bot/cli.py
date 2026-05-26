"""CLI entry point: place MARKET and LIMIT orders on Binance Futures Testnet."""

import logging
import os
import sys
from pathlib import Path

# Ensure package is importable when running as python cli.py or python -m trading_bot.cli
_root = Path(__file__).resolve().parent
if str(_root) not in sys.path:
    sys.path.insert(0, str(_root))

import typer
from dotenv import load_dotenv

from bot.logging_config import setup_logging
from bot.client import BinanceFuturesClient, BinanceFuturesClientError
from bot.orders import (
    place_order,
    format_order_summary,
    format_order_response,
)
from bot.validators import ValidationError

app = typer.Typer(
    name="trading-bot",
    help="Place MARKET and LIMIT orders on Binance Futures Testnet (USDT-M).",
)

# Load .env from project root (trading_bot folder or parent)
load_dotenv(_root / ".env")
load_dotenv(_root.parent / ".env")

logger = setup_logging(log_dir=str(_root / "logs"), log_level=logging.INFO)


def _normalize_env_key(value: str) -> str:
    """Strip whitespace and remove surrounding quotes from .env values."""
    s = (value or "").strip()
    if len(s) >= 2 and (s[0], s[-1]) in (('"', '"'), ("'", "'")):
        s = s[1:-1].strip()
    return s


def _get_client() -> BinanceFuturesClient:
    api_key = _normalize_env_key(os.environ.get("BINANCE_API_KEY", ""))
    api_secret = _normalize_env_key(os.environ.get("BINANCE_API_SECRET", ""))
    if not api_key or not api_secret:
        typer.echo("Error: BINANCE_API_KEY and BINANCE_API_SECRET must be set (e.g. in .env).", err=True)
        raise typer.Exit(1)
    return BinanceFuturesClient(api_key=api_key, api_secret=api_secret)


@app.callback(invoke_without_command=True)
def main(
    symbol: str = typer.Option(..., "--symbol", "-s", help="Trading pair, e.g. BTCUSDT"),
    side: str = typer.Option(..., "--side", help="BUY or SELL"),
    order_type: str = typer.Option(..., "--type", "-t", help="MARKET or LIMIT"),
    quantity: str = typer.Option(..., "--quantity", "-q", help="Order quantity"),
    price: str | None = typer.Option(None, "--price", "-p", help="Limit price (required for LIMIT orders)"),
) -> None:
    """
    Place a MARKET or LIMIT order on Binance Futures Testnet.
    Example: cli.py -s BTCUSDT --side BUY -t LIMIT -q 0.001 -p 50000
    """
    try:
        typer.echo(format_order_summary(symbol, side, order_type, quantity, price))
        client = _get_client()
        response = place_order(
            client=client,
            symbol=symbol,
            side=side,
            order_type=order_type,
            quantity=quantity,
            price=price,
        )
        typer.echo(format_order_response(response))
        status = (response.get("status") or "").upper()
        if status == "FILLED" or status == "NEW":
            typer.echo("Success: order placed.")
        else:
            typer.echo(f"Order placed with status: {status}")
    except ValidationError as e:
        logger.warning("Validation error: %s", e)
        typer.echo(f"Validation error: {e}", err=True)
        raise typer.Exit(1)
    except BinanceFuturesClientError as e:
        logger.error("API/client error: %s", e)
        msg = str(e)
        typer.echo(f"Error: {msg}", err=True)
        if "-2014" in msg or "API-key format invalid" in msg:
            typer.echo(
                "Hint: Use API keys from Binance FUTURES TESTNET only: https://testnet.binancefuture.com\n"
                "      In .env use plain lines (no quotes): BINANCE_API_KEY=your_key",
                err=True,
            )
        elif "-2015" in msg or "Invalid API-key, IP, or permissions" in msg:
            typer.echo(
                "Hint: -2015 = key recognized but not allowed to trade. On testnet.binancefuture.com:\n"
                "      1. API key must have 'Enable Futures' / trading permission.\n"
                "      2. If 'Restrict access to trusted IPs' is ON, add your IP or turn it OFF for testnet.",
                err=True,
            )
        raise typer.Exit(1)
    except Exception as e:
        logger.exception("Unexpected error")
        typer.echo(f"Unexpected error: {e}", err=True)
        raise typer.Exit(1)


if __name__ == "__main__":
    app()
