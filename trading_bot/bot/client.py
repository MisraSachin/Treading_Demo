"""Binance Futures Testnet (USDT-M) API client."""

import hashlib
import hmac
import logging
import time
from typing import Any
from urllib.parse import urlencode

import requests

logger = logging.getLogger("trading_bot.client")

BASE_URL = "https://testnet.binancefuture.com"
ORDER_ENDPOINT = "/fapi/v1/order"


class BinanceFuturesClientError(Exception):
    """Raised when the Binance API returns an error or request fails."""

    def __init__(self, message: str, response: requests.Response | None = None):
        super().__init__(message)
        self.response = response


class BinanceFuturesClient:
    """HTTP client for Binance Futures Testnet (USDT-M) signed endpoints."""

    def __init__(
        self,
        api_key: str,
        api_secret: str,
        base_url: str = BASE_URL,
        timeout: int = 10,
        recv_window: int = 5000,
    ):
        if not api_key or not api_secret:
            raise ValueError("api_key and api_secret are required.")
        # Normalize: strip whitespace and remove surrounding quotes (e.g. from .env)
        self.api_key = api_key.strip().strip('"').strip("'").strip()
        self.api_secret = api_secret.strip().strip('"').strip("'").strip()
        if not self.api_key or not self.api_secret:
            raise ValueError("api_key and api_secret cannot be empty after trimming.")
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self.recv_window = recv_window

    def _sign(self, params: dict[str, Any]) -> str:
        """Compute HMAC-SHA256 signature for the query string."""
        query = urlencode(params)
        signature = hmac.new(
            self.api_secret.encode("utf-8"),
            query.encode("utf-8"),
            hashlib.sha256,
        ).hexdigest()
        return signature

    def _request(
        self,
        method: str,
        path: str,
        params: dict[str, Any] | None = None,
        signed: bool = True,
    ) -> dict[str, Any]:
        """
        Send HTTP request. For signed endpoints, adds timestamp and signature.
        Returns JSON body; raises BinanceFuturesClientError on HTTP or API error.
        """
        params = dict(params) if params else {}
        if signed:
            params["timestamp"] = int(time.time() * 1000)
            params["recvWindow"] = self.recv_window
            params["signature"] = self._sign(params)

        url = f"{self.base_url}{path}"
        headers = {"X-MBX-APIKEY": self.api_key}

        logger.info("Request: %s %s params=%s", method, url, {k: v for k, v in params.items() if k != "signature"})

        try:
            if method.upper() == "GET":
                resp = requests.get(url, params=params, headers=headers, timeout=self.timeout)
            else:
                resp = requests.post(url, params=params, headers=headers, timeout=self.timeout)
        except requests.RequestException as e:
            logger.exception("Network error calling Binance API")
            raise BinanceFuturesClientError(f"Network error: {e}") from e

        logger.info("Response status=%s body=%s", resp.status_code, resp.text[:500] if resp.text else "")

        try:
            data = resp.json()
        except ValueError:
            raise BinanceFuturesClientError(
                f"Invalid JSON response: {resp.text[:200]}",
                response=resp,
            )

        if resp.status_code != 200:
            msg = data.get("msg", data.get("message", resp.text))
            code = data.get("code", resp.status_code)
            logger.error("API error: code=%s msg=%s", code, msg)
            raise BinanceFuturesClientError(f"API error [{code}]: {msg}", response=resp)

        if "code" in data and data["code"] != 0 and data["code"] != 200:
            msg = data.get("msg", data.get("message", "Unknown error"))
            logger.error("API error: code=%s msg=%s", data["code"], msg)
            raise BinanceFuturesClientError(f"API error [{data['code']}]: {msg}", response=resp)

        return data

    def place_order(
        self,
        symbol: str,
        side: str,
        order_type: str,
        quantity: str,
        price: str | None = None,
        time_in_force: str = "GTC",
        new_order_resp_type: str = "RESULT",
    ) -> dict[str, Any]:
        """
        Place a single order (MARKET or LIMIT) on USDT-M Futures.
        Returns the order response (orderId, status, executedQty, avgPrice, etc.).
        """
        params: dict[str, Any] = {
            "symbol": symbol,
            "side": side,
            "type": order_type,
            "quantity": quantity,
            "newOrderRespType": new_order_resp_type,
        }
        if order_type == "LIMIT":
            if not price:
                raise ValueError("Price is required for LIMIT orders.")
            params["price"] = price
            params["timeInForce"] = time_in_force

        return self._request("POST", ORDER_ENDPOINT, params=params, signed=True)
