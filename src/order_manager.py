"""Manage order lifecycle for game moneyline markets."""

import logging
from dataclasses import dataclass, field
from datetime import datetime

from .config import Config
from .market_matcher import MatchedGame, PolymarketGameMarket
from .odds_converter import american_to_implied_prob, remove_vig, prob_to_polymarket_price
from .polymarket_client import PolymarketClient

logger = logging.getLogger(__name__)


@dataclass
class ActiveOrder:
    order_id: str
    token_id: str
    condition_id: str
    side: str  # "buy"
    price: float
    size: float
    team: str
    placed_at: datetime = field(default_factory=datetime.now)


@dataclass
class GamePosition:
    """Tracks orders for one game's moneyline."""

    event_title: str
    condition_id: str
    home_team: str
    away_team: str
    home_fair_price: float = 0.0
    away_fair_price: float = 0.0
    active_orders: list[ActiveOrder] = field(default_factory=list)

    @property
    def exposure(self) -> float:
        return sum(o.size * o.price for o in self.active_orders)


class OrderManager:
    """Manages orders across all game moneyline markets."""

    def __init__(self, config: Config, poly_client: PolymarketClient):
        self.config = config
        self.poly = poly_client
        # Key: condition_id → GamePosition
        self.positions: dict[str, GamePosition] = {}

    @property
    def total_exposure(self) -> float:
        return sum(p.exposure for p in self.positions.values())

    def update_game(self, matched: MatchedGame) -> int:
        """Update orders for a matched game.

        Returns 1 if orders were placed/updated, 0 otherwise.
        """
        poly = matched.poly_market
        odds = matched.sportsbook_odds

        # Convert sportsbook odds to fair probabilities
        home_odds = None
        away_odds = None
        for team_name, american_odds in odds.items():
            if team_name == matched.sport_event.home_team:
                home_odds = american_odds
            elif team_name == matched.sport_event.away_team:
                away_odds = american_odds

        if home_odds is None or away_odds is None:
            logger.warning(f"Missing odds for {poly.event_title}")
            return 0

        # Calculate fair prices
        home_implied = american_to_implied_prob(home_odds)
        away_implied = american_to_implied_prob(away_odds)
        fair_home, fair_away = remove_vig([home_implied, away_implied])
        home_price = prob_to_polymarket_price(fair_home)
        away_price = prob_to_polymarket_price(fair_away)

        # Check if price changed enough from existing position
        existing = self.positions.get(poly.condition_id)
        if existing:
            home_delta = abs(home_price - existing.home_fair_price)
            away_delta = abs(away_price - existing.away_fair_price)
            if home_delta < self.config.min_price_delta and away_delta < self.config.min_price_delta:
                return 0
            # Cancel old orders before placing new ones
            self._cancel_position_orders(existing)

        # Check exposure limit
        order_cost = self.config.order_size * 2  # Two sides
        if self.total_exposure + order_cost > self.config.max_exposure:
            logger.warning(
                f"Exposure limit ({self.total_exposure:.0f}/"
                f"{self.config.max_exposure:.0f}). Skipping {poly.event_title}."
            )
            return 0

        # Build position
        position = GamePosition(
            event_title=poly.event_title,
            condition_id=poly.condition_id,
            home_team=matched.sport_event.home_team,
            away_team=matched.sport_event.away_team,
            home_fair_price=home_price,
            away_fair_price=away_price,
        )

        # Place orders
        bid_price_home = round(max(0.01, home_price - self.config.spread), 2)
        bid_price_away = round(max(0.01, away_price - self.config.spread), 2)

        poly_home_str = f"${poly.home_price:.3f}" if poly.home_price else "N/A"
        poly_away_str = f"${poly.away_price:.3f}" if poly.away_price else "N/A"

        if self.config.dry_run:
            logger.info(
                f"  {poly.event_title:40s} | "
                f"{matched.sport_event.home_team}: fair=${home_price:.2f} poly={poly_home_str} bid=${bid_price_home:.2f} | "
                f"{matched.sport_event.away_team}: fair=${away_price:.2f} poly={poly_away_str} bid=${bid_price_away:.2f}"
            )
            position.active_orders = [
                ActiveOrder(
                    order_id="dry-run-home",
                    token_id=poly.home_token_id,
                    condition_id=poly.condition_id,
                    side="buy",
                    price=bid_price_home,
                    size=self.config.order_size,
                    team=matched.sport_event.home_team,
                ),
                ActiveOrder(
                    order_id="dry-run-away",
                    token_id=poly.away_token_id,
                    condition_id=poly.condition_id,
                    side="buy",
                    price=bid_price_away,
                    size=self.config.order_size,
                    team=matched.sport_event.away_team,
                ),
            ]
            self.positions[poly.condition_id] = position
            return 1

        # Place BUY on home team YES token
        self._place_order(position, poly.home_token_id, bid_price_home,
                          matched.sport_event.home_team, poly.condition_id, poly.neg_risk)

        # Place BUY on away team YES token
        self._place_order(position, poly.away_token_id, bid_price_away,
                          matched.sport_event.away_team, poly.condition_id, poly.neg_risk)

        self.positions[poly.condition_id] = position
        return 1

    def _place_order(
        self, position: GamePosition, token_id: str, price: float,
        team: str, condition_id: str, neg_risk: bool,
    ) -> None:
        """Place a single BUY limit order."""
        try:
            resp = self.poly.place_limit_order(
                token_id=token_id,
                price=price,
                size=self.config.order_size,
                side="buy",
                neg_risk=neg_risk,
            )
            if resp.get("success"):
                position.active_orders.append(
                    ActiveOrder(
                        order_id=resp.get("orderID", resp.get("orderId", "")),
                        token_id=token_id,
                        condition_id=condition_id,
                        side="buy",
                        price=price,
                        size=self.config.order_size,
                        team=team,
                    )
                )
                logger.info(f"  Placed BUY {team}: {self.config.order_size} @ ${price:.2f}")
            else:
                logger.error(f"  Order failed for {team}: {resp}")
        except Exception as e:
            logger.error(f"  Failed BUY for {team}: {e}")

    def _cancel_position_orders(self, position: GamePosition) -> None:
        """Cancel all orders for a game position."""
        for order in position.active_orders:
            if self.config.dry_run:
                continue
            try:
                self.poly.cancel_order(order.order_id)
            except Exception as e:
                logger.error(f"Failed to cancel {order.order_id}: {e}")
        position.active_orders.clear()

    def cancel_all(self) -> None:
        """Cancel all tracked orders."""
        if self.config.dry_run:
            logger.info("[DRY RUN] Would cancel all orders")
            self.positions.clear()
            return
        try:
            self.poly.cancel_all_orders()
        except Exception as e:
            logger.error(f"Failed to cancel all: {e}")
        self.positions.clear()

    def get_status(self) -> dict:
        """Get current bot status summary."""
        return {
            "total_games": len(self.positions),
            "total_orders": sum(len(p.active_orders) for p in self.positions.values()),
            "total_exposure": self.total_exposure,
            "max_exposure": self.config.max_exposure,
        }
