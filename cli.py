#!/usr/bin/env python3
"""
cli.py — entry point for the Binance Futures testnet trading bot

Usage examples:
  python cli.py --symbol BTCUSDT --side BUY --type MARKET --qty 0.01
  python cli.py --symbol ETHUSDT --side SELL --type LIMIT --qty 0.1 --price 3200
  python cli.py --symbol BTCUSDT --side SELL --type STOP_MARKET --qty 0.01 --price 58000
"""

import argparse
import os
import sys

from bot.logging_config import get_logger
from bot.orders import place_order, print_order_summary

log = get_logger("cli")


def build_parser():
    p = argparse.ArgumentParser(
        prog="trading_bot",
        description="Place orders on Binance Futures Testnet (USDT-M)",
        formatter_class=argparse.RawTextHelpFormatter
    )
    p.add_argument("--symbol",  required=True, help="Trading pair, e.g. BTCUSDT")
    p.add_argument("--side",    required=True, choices=["BUY", "SELL"], help="BUY or SELL")
    p.add_argument("--type",    required=True, dest="order_type",
                   choices=["MARKET", "LIMIT", "STOP_MARKET"],
                   help="MARKET, LIMIT, or STOP_MARKET")
    p.add_argument("--qty",     required=True, dest="quantity", help="Order quantity")
    p.add_argument("--price",   required=False, default=None,
                   help="Limit / stop price (required for LIMIT and STOP_MARKET)")
    p.add_argument("--api-key", dest="api_key", default=None,
                   help="Binance API key (or set BINANCE_API_KEY env var)")
    p.add_argument("--secret",  dest="secret", default=None,
                   help="Binance secret key (or set BINANCE_SECRET_KEY env var)")
    return p


def main():
    parser = build_parser()
    args = parser.parse_args()

    api_key = args.api_key or os.environ.get("BINANCE_API_KEY")
    secret  = args.secret  or os.environ.get("BINANCE_SECRET_KEY")

    if not api_key or not secret:
        print("[ERROR] API key and secret are required.")
        print("  Set BINANCE_API_KEY and BINANCE_SECRET_KEY as env vars, or pass --api-key / --secret")
        sys.exit(1)

    params = {
        "symbol":     args.symbol.upper(),
        "side":       args.side.upper(),
        "order_type": args.order_type.upper(),
        "quantity":   args.quantity,
        "price":      args.price,
    }

    print(f"\n[INFO] Submitting {params['order_type']} {params['side']} order for {params['symbol']}...")

    try:
        result = place_order(
            api_key=api_key,
            secret=secret,
            symbol=params["symbol"],
            side=params["side"],
            order_type=params["order_type"],
            quantity=params["quantity"],
            price=params["price"],
        )
        print_order_summary(params, result)
        print("[SUCCESS] Order placed.")

    except ValueError as e:
        log.error(f"Validation error: {e}")
        print(f"[ERROR] {e}")
        sys.exit(1)

    except RuntimeError as e:
        log.error(f"API error: {e}")
        print(f"[ERROR] {e}")
        sys.exit(1)

    except Exception as e:
        log.exception(f"Unexpected error: {e}")
        print(f"[ERROR] Something went wrong: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
