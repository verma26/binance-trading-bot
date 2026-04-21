from bot.client import BinanceClient
from bot.logging_config import get_logger
from bot import validators

log = get_logger(__name__)


def place_order(api_key: str, secret: str, symbol: str, side: str, order_type: str, quantity, price=None):
    # validate everything before touching the API
    symbol = validators.validate_symbol(symbol)
    side = validators.validate_side(side)
    order_type = validators.validate_order_type(order_type)
    quantity = validators.validate_quantity(quantity)
    price = validators.validate_price(price, order_type)

    log.info(f"Placing {order_type} {side} order — {symbol} qty={quantity}" + (f" price={price}" if price else ""))

    client = BinanceClient(api_key=api_key, secret=secret)

    result = client.place_order(
        symbol=symbol,
        side=side,
        order_type=order_type,
        quantity=quantity,
        price=price
    )

    log.info(f"Order placed successfully | orderId={result.get('orderId')} status={result.get('status')}")

    return result


def print_order_summary(params: dict, result: dict):
    print("\n── Order Request ──────────────────────────")
    print(f"  Symbol     : {params.get('symbol')}")
    print(f"  Side       : {params.get('side')}")
    print(f"  Type       : {params.get('order_type')}")
    print(f"  Quantity   : {params.get('quantity')}")
    if params.get("price"):
        print(f"  Price      : {params.get('price')}")

    print("\n── Order Response ─────────────────────────")
    print(f"  Order ID   : {result.get('orderId')}")
    print(f"  Status     : {result.get('status')}")
    print(f"  Exec Qty   : {result.get('executedQty', '0')}")

    avg = result.get("avgPrice") or result.get("price", "N/A")
    print(f"  Avg Price  : {avg}")
    print(f"  Client OID : {result.get('clientOrderId', 'N/A')}")
    print("───────────────────────────────────────────\n")
