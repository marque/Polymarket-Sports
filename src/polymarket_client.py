"""Polymarket CLOB API wrapper."""

import json
import logging
from dataclasses import dataclass

import requests
from py_clob_client.client import ClobClient
from py_clob_client.clob_types import (
    BookParams,
    MarketOrderArgs,
    OpenOrderParams,
    OrderArgs,
    OrderType,
)
from py_clob_client.order_builder.constants import BUY, SELL

from .config import Config

logger = logging.getLogger(__name__)

GAMMA_API = "https://gamma-api.polymarket.com"


@dataclass
class PolymarketMarket:
    condition_id: str
    question: str
    tokens: list[dict]  # [{"token_id": "...", "outcome": "Yes"}, ...]
    neg_risk: bool
    active: bool
    closed: bool
    end_date_iso: str
    game_start_time: str  # For sports markets
    description: str
    tags: list[str]

    @property
    def yes_token_id(self) -> str | None:
        for t in self.tokens:
            if t.get("outcome", "").lower() == "yes":
                return t.get("token_id")
        return self.tokens[0].get("token_id") if self.tokens else None

    @property
    def no_token_id(self) -> str | None:
        for t in self.tokens:
            if t.get("outcome", "").lower() == "no":
                return t.get("token_id")
        return self.tokens[1].get("token_id") if len(self.tokens) > 1 else None


class PolymarketClient:
    """Wraps py-clob-client with market discovery via Gamma API."""

    def __init__(self, config: Config):
        self.config = config
        self.client: ClobClient | None = None
        self._initialized = False

    def initialize(self) -> None:
        """Set up the CLOB client and API credentials."""
        self.client = ClobClient(
            host=self.config.polymarket_host,
            chain_id=self.config.polymarket_chain_id,
            key=self.config.private_key,
            signature_type=self.config.signature_type,
            funder=self.config.funder_address if self.config.funder_address else None,
        )

        # Use existing API creds or generate new ones
        if self.config.api_key and self.config.api_secret and self.config.api_passphrase:
            from py_clob_client.clob_types import ApiCreds
            creds = ApiCreds(
                api_key=self.config.api_key,
                api_secret=self.config.api_secret,
                api_passphrase=self.config.api_passphrase,
            )
        else:
            logger.info("No API credentials found. Deriving new ones...")
            creds = self.client.create_or_derive_api_creds()
            logger.info(
                "API credentials generated. Save these to .env:\n"
                f"  POLYMARKET_API_KEY={creds.api_key}\n"
                f"  POLYMARKET_API_SECRET={creds.api_secret}\n"
                f"  POLYMARKET_API_PASSPHRASE={creds.api_passphrase}"
            )

        self.client.set_api_creds(creds)
        self._initialized = True
        logger.info("Polymarket client initialized")

    def _ensure_init(self) -> None:
        if not self._initialized or self.client is None:
            raise RuntimeError("PolymarketClient not initialized. Call initialize() first.")

    # === Market Discovery (Gamma API) ===

    def search_sports_markets(
        self, sport_tag: str | None = None, limit: int = 100
    ) -> list[PolymarketMarket]:
        """Search Polymarket for active sports markets via Gamma API."""
        params: dict = {
            "active": "true",
            "closed": "false",
            "limit": str(limit),
            "order": "startDate",
            "ascending": "true",
        }

        if sport_tag:
            params["tag"] = sport_tag

        resp = requests.get(f"{GAMMA_API}/markets", params=params, timeout=15)
        resp.raise_for_status()

        markets = []
        for m in resp.json():
            # Filter for sports-related markets
            tags = m.get("tags", [])
            if not tags:
                tags = []
            if isinstance(tags, str):
                try:
                    tags = json.loads(tags)
                except (json.JSONDecodeError, TypeError):
                    tags = [tags]

            markets.append(
                PolymarketMarket(
                    condition_id=m.get("conditionId", ""),
                    question=m.get("question", ""),
                    tokens=m.get("clobTokenIds", []),
                    neg_risk=m.get("negRisk", False),
                    active=m.get("active", False),
                    closed=m.get("closed", False),
                    end_date_iso=m.get("endDate", ""),
                    game_start_time=m.get("gameStartTime", ""),
                    description=m.get("description", ""),
                    tags=tags,
                )
            )

        return markets

    def get_events_with_markets(
        self, tag: str | None = None, limit: int = 50
    ) -> list[dict]:
        """Get events (which group multiple markets) from Gamma API."""
        params: dict = {
            "active": "true",
            "closed": "false",
            "limit": str(limit),
            "order": "startDate",
            "ascending": "true",
        }
        if tag:
            params["tag"] = tag

        resp = requests.get(f"{GAMMA_API}/events", params=params, timeout=15)
        resp.raise_for_status()
        return resp.json()

    # === Order Book ===

    def get_orderbook(self, token_id: str) -> dict:
        """Get the current order book for a token."""
        self._ensure_init()
        return self.client.get_order_book(token_id)

    def get_midpoint(self, token_id: str) -> float:
        """Get midpoint price for a token."""
        self._ensure_init()
        mid = self.client.get_midpoint(token_id)
        return float(mid) if mid else 0.0

    def get_price(self, token_id: str, side: str = "buy") -> float:
        """Get best bid or ask price."""
        self._ensure_init()
        price = self.client.get_price(token_id, side)
        return float(price) if price else 0.0

    # === Order Management ===

    def place_limit_order(
        self,
        token_id: str,
        price: float,
        size: float,
        side: str,
        neg_risk: bool = False,
    ) -> dict:
        """Place a GTC limit order."""
        self._ensure_init()

        order_side = BUY if side.lower() == "buy" else SELL

        order_args = OrderArgs(
            token_id=token_id,
            price=price,
            size=size,
            side=order_side,
        )

        signed_order = self.client.create_order(order_args)
        resp = self.client.post_order(signed_order, OrderType.GTC)

        logger.info(
            f"Placed {side} order: {size} shares @ ${price:.2f} "
            f"(token: {token_id[:12]}...) -> {resp}"
        )
        return resp

    def cancel_order(self, order_id: str) -> dict:
        """Cancel a single order."""
        self._ensure_init()
        resp = self.client.cancel(order_id)
        logger.info(f"Cancelled order {order_id}: {resp}")
        return resp

    def cancel_all_orders(self) -> dict:
        """Cancel all open orders."""
        self._ensure_init()
        resp = self.client.cancel_all()
        logger.info(f"Cancelled all orders: {resp}")
        return resp

    def get_open_orders(self) -> list[dict]:
        """Get all open orders."""
        self._ensure_init()
        return self.client.get_orders(OpenOrderParams())

    def cancel_market_orders(
        self, condition_id: str, token_id: str | None = None
    ) -> dict:
        """Cancel all orders for a specific market."""
        self._ensure_init()
        kwargs = {"market": condition_id}
        if token_id:
            kwargs["asset_id"] = token_id
        return self.client.cancel_market_orders(**kwargs)
