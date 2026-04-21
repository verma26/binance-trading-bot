from decimal import Decimal, InvalidOperation


def validate_symbol(symbol: str) -> str:
    s = symbol.strip().upper()
    if not s or not s.isalnum():
        raise ValueError(f"Bad symbol: '{symbol}' — should be something like BTCUSDT")
    return s


def validate_side(side: str) -> str:
    s = side.strip().upper()
    if s not in ("BUY", "SELL"):
        raise ValueError(f"Side must be BUY or SELL, got '{side}'")
    return s


def validate_order_type(order_type: str) -> str:
    t = order_type.strip().upper()
    if t not in ("MARKET", "LIMIT", "STOP_MARKET"):
        raise ValueError(f"Order type must be MARKET, LIMIT, or STOP_MARKET — got '{order_type}'")
    return t


def validate_quantity(qty) -> str:
    try:
        q = Decimal(str(qty))
    except InvalidOperation:
        raise ValueError(f"Quantity '{qty}' doesn't look like a number")
    if q <= 0:
        raise ValueError("Quantity has to be greater than zero")
    return str(q)


def validate_price(price, order_type: str):
    if order_type == "MARKET":
        # just ignore if someone passes price for market order
        return None

    if price is None:
        raise ValueError(f"Price is required for {order_type} orders")

    try:
        p = Decimal(str(price))
    except InvalidOperation:
        raise ValueError(f"Price '{price}' doesn't look like a number")

    if p <= 0:
        raise ValueError("Price must be greater than zero")

    return str(p)
