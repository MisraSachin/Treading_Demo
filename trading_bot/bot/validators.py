"""Input validation for symbol, side, order type, quantity, and price."""

import logging
from decimal import Decimal, InvalidOperation
from typing import Tuple

logger = logging.getLogger("trading_bot.validators")

SIDES = frozenset({"BUY", "SELL"})
ORDER_TYPES = frozenset({"MARKET", "LIMIT"})


class ValidationError(ValueError):
    """Raised when user input fails validation."""

    pass


def validate_symbol(symbol: str) -> str:
    """Validate and normalize symbol (e.g. btcusdt -> BTCUSDT)."""
    if not symbol or not isinstance(symbol, str):
        raise ValidationError("Symbol is required and must be a non-empty string.")
    s = symbol.strip().upper()
    if not s.isalnum():
        raise ValidationError("Symbol must be alphanumeric (e.g. BTCUSDT).")
    return s


def validate_side(side: str) -> str:
    """Validate side: BUY or SELL."""
    if not side or not isinstance(side, str):
        raise ValidationError("Side is required and must be BUY or SELL.")
    s = side.strip().upper()
    if s not in SIDES:
        raise ValidationError(f"Side must be one of: {', '.join(sorted(SIDES))}.")
    return s


def validate_order_type(order_type: str) -> str:
    """Validate order type: MARKET or LIMIT."""
    if not order_type or not isinstance(order_type, str):
        raise ValidationError("Order type is required and must be MARKET or LIMIT.")
    t = order_type.strip().upper()
    if t not in ORDER_TYPES:
        raise ValidationError(f"Order type must be one of: {', '.join(sorted(ORDER_TYPES))}.")
    return t


def validate_quantity(quantity: str) -> str:
    """Validate quantity: positive decimal string."""
    if quantity is None or (isinstance(quantity, str) and not quantity.strip()):
        raise ValidationError("Quantity is required.")
    try:
        q = Decimal(str(quantity).strip())
    except InvalidOperation:
        raise ValidationError("Quantity must be a valid positive number.")
    if q <= 0:
        raise ValidationError("Quantity must be greater than zero.")
    return str(q)


def validate_price(price: str | None, order_type: str) -> str | None:
    """Validate price: required for LIMIT, must be positive. Ignored for MARKET."""
    if order_type == "MARKET":
        return None
    if price is None or (isinstance(price, str) and not price.strip()):
        raise ValidationError("Price is required for LIMIT orders.")
    try:
        p = Decimal(str(price).strip())
    except InvalidOperation:
        raise ValidationError("Price must be a valid positive number.")
    if p <= 0:
        raise ValidationError("Price must be greater than zero.")
    return str(p)


def validate_order_input(
    symbol: str,
    side: str,
    order_type: str,
    quantity: str,
    price: str | None = None,
) -> Tuple[str, str, str, str, str | None]:
    """
    Validate all order inputs. Returns (symbol, side, order_type, quantity, price).
    price is None for MARKET orders.
    """
    symbol = validate_symbol(symbol)
    side = validate_side(side)
    order_type = validate_order_type(order_type)
    quantity = validate_quantity(quantity)
    price = validate_price(price, order_type)
    logger.debug(
        "Validated order input: symbol=%s side=%s type=%s quantity=%s price=%s",
        symbol, side, order_type, quantity, price,
    )
    return symbol, side, order_type, quantity, price
