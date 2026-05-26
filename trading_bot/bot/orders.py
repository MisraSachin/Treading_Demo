"""Order placement logic: validation + client call + response formatting."""

import logging
from typing import Any

from .client import BinanceFuturesClient, BinanceFuturesClientError
from .validators import ValidationError, validate_order_input

logger = logging.getLogger("trading_bot.orders")


def place_order(
    client: BinanceFuturesClient,
    symbol: str,
    side: str,
    order_type: str,
    quantity: str,
    price: str | None = None,
) -> dict[str, Any]:
    """
    Validate inputs, place order via client, and return raw API response.
    Raises ValidationError on invalid input, BinanceFuturesClientError on API/network error.
    """
    symbol, side, order_type, quantity, price = validate_order_input(
        symbol, side, order_type, quantity, price
    )
    logger.info(
        "Placing order: symbol=%s side=%s type=%s quantity=%s price=%s",
        symbol, side, order_type, quantity, price,
    )
    return client.place_order(
        symbol=symbol,
        side=side,
        order_type=order_type,
        quantity=quantity,
        price=price,
    )


def format_order_summary(
    symbol: str,
    side: str,
    order_type: str,
    quantity: str,
    price: str | None,
) -> str:
    """Human-readable summary of the order request."""
    lines = [
        "--- Order request ---",
        f"  Symbol:     {symbol}",
        f"  Side:       {side}",
        f"  Type:       {order_type}",
        f"  Quantity:   {quantity}",
    ]
    if price:
        lines.append(f"  Price:      {price}")
    lines.append("---")
    return "\n".join(lines)


def format_order_response(response: dict[str, Any]) -> str:
    """Human-readable summary of the order response."""
    order_id = response.get("orderId", "N/A")
    status = response.get("status", "N/A")
    executed_qty = response.get("executedQty", "0")
    avg_price = response.get("avgPrice", "0")
    orig_qty = response.get("origQty", "N/A")
    client_order_id = response.get("clientOrderId", "N/A")
    lines = [
        "--- Order response ---",
        f"  orderId:        {order_id}",
        f"  clientOrderId:  {client_order_id}",
        f"  status:         {status}",
        f"  origQty:        {orig_qty}",
        f"  executedQty:    {executed_qty}",
        f"  avgPrice:       {avg_price}",
        "---",
    ]
    return "\n".join(lines)
