import hashlib
import hmac
import time
import os
from urllib.parse import urlencode

import requests

from bot.logging_config import get_logger

log = get_logger(__name__)

BASE_URL = "https://testnet.binancefuture.com"


class BinanceClient:
    def __init__(self, api_key: str = None, secret: str = None):
        self.api_key = api_key or os.environ.get("BINANCE_API_KEY", "")
        self.secret = secret or os.environ.get("BINANCE_SECRET_KEY", "")

        if not self.api_key or not self.secret:
            raise ValueError(
                "API key and secret are required. Set BINANCE_API_KEY and "
                "BINANCE_SECRET_KEY env vars or pass them directly."
            )

        self.session = requests.Session()
        self.session.headers.update({
            "X-MBX-APIKEY": self.api_key,
            "Content-Type": "application/x-www-form-urlencoded"
        })

    def _sign(self, params: dict) -> dict:
        params["timestamp"] = int(time.time() * 1000)
        query = urlencode(params)
        sig = hmac.new(
            self.secret.encode("utf-8"),
            query.encode("utf-8"),
            hashlib.sha256
        ).hexdigest()
        params["signature"] = sig
        return params

    def _post(self, endpoint: str, params: dict) -> dict:
        signed = self._sign(params)
        url = f"{BASE_URL}{endpoint}"

        log.debug(f"POST {url} | params: { {k: v for k, v in signed.items() if k != 'signature'} }")

        try:
            resp = self.session.post(url, data=signed, timeout=10)
        except requests.exceptions.ConnectionError:
            log.error("Network error — couldn't reach Binance testnet")
            raise
        except requests.exceptions.Timeout:
            log.error("Request timed out after 10s")
            raise

        log.debug(f"Response {resp.status_code}: {resp.text}")

        data = resp.json()

        if resp.status_code != 200:
            code = data.get("code", resp.status_code)
            msg = data.get("msg", resp.text)
            log.error(f"API error {code}: {msg}")
            raise RuntimeError(f"Binance API error {code}: {msg}")

        return data

    def place_order(self, symbol: str, side: str, order_type: str, quantity: str, price: str = None) -> dict:
        params = {
            "symbol": symbol,
            "side": side,
            "type": order_type,
            "quantity": quantity,
        }

        if order_type == "LIMIT":
            params["price"] = price
            params["timeInForce"] = "GTC"

        elif order_type == "STOP_MARKET":
            # for stop market, price is the stopPrice
            params["stopPrice"] = price

        return self._post("/fapi/v1/order", params)
