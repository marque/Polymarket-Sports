"""Main entry point - runs the game odds mirroring loop."""

import asyncio
import json
import logging
import signal
import sys
import time

from .config import Config
from .market_matcher import GameMatcher
from .odds_fetcher import OddsFetcher
from .order_manager import OrderManager
from .polymarket_client import PolymarketClient

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)-8s | %(name)-25s | %(message)s",
    datefmt="%H:%M:%S",
)
logger = logging.getLogger(__name__)


class Bot:
    """Polymarket sports game odds mirroring bot."""

    def __init__(self, config: Config):
        self.config = config
        self.odds_fetcher = OddsFetcher(config)
        self.poly_client = PolymarketClient(config)
        self.matcher = GameMatcher()
        self.order_manager = OrderManager(config, self.poly_client)
        self._running = False

    def initialize(self) -> None:
        """Initialize all components."""
        logger.info("=" * 60)
        logger.info("Polymarket Sports Game Mirror Bot")
        logger.info("=" * 60)

        if self.config.dry_run:
            logger.info("*** DRY RUN MODE - No real orders ***")

        logger.info(f"Sports: {', '.join(self.config.sports)}")
        logger.info(f"Bookmakers: {', '.join(self.config.bookmakers)}")
        logger.info(f"Order size: ${self.config.order_size}")
        logger.info(f"Max exposure: ${self.config.max_exposure}")
        logger.info(f"Spread: {self.config.spread}")
        logger.info(f"Poll interval: {self.config.poll_interval}s")
        logger.info(f"Min price delta: {self.config.min_price_delta}")

        if not self.config.dry_run:
            self.poly_client.initialize()
        else:
            logger.info("Skipping Polymarket auth in dry run mode")

    def run_cycle(self) -> dict:
        """Run one cycle: fetch game odds → match → update orders."""
        cycle_start = time.time()

        # 1. Fetch game odds from sportsbooks
        logger.info("--- Fetching sportsbook game odds ---")
        all_events = self.odds_fetcher.get_all_odds()
        upcoming = [e for e in all_events if e.is_upcoming]
        logger.info(f"Got {len(upcoming)} upcoming games ({len(all_events)} total)")

        if not upcoming:
            return {"games": 0, "matched": 0, "updated": 0}

        # 2. Match to Polymarket game markets
        logger.info("--- Matching to Polymarket ---")
        matches = self.matcher.match_all_games(upcoming)

        # 3. Update orders
        logger.info("--- Updating orders ---")
        total_updated = 0
        for match in matches:
            try:
                updated = self.order_manager.update_game(match)
                total_updated += updated
            except Exception as e:
                logger.error(
                    f"Error updating {match.poly_market.event_title}: {e}",
                    exc_info=True,
                )

        # 4. Status
        status = self.order_manager.get_status()
        elapsed = time.time() - cycle_start

        logger.info(f"--- Cycle done in {elapsed:.1f}s ---")
        logger.info(
            f"Games: {len(upcoming)} | Matched: {len(matches)} | "
            f"Updated: {total_updated} | "
            f"Orders: {status['total_orders']} | "
            f"Exposure: ${status['total_exposure']:.2f}/{self.config.max_exposure}"
        )

        if self.odds_fetcher.credits_remaining is not None:
            logger.info(
                f"Odds API credits remaining: {self.odds_fetcher.credits_remaining}"
            )

        return {
            "games": len(upcoming),
            "matched": len(matches),
            "updated": total_updated,
            **status,
        }

    async def run_loop(self) -> None:
        """Main async loop."""
        self._running = True

        while self._running:
            try:
                self.run_cycle()
            except KeyboardInterrupt:
                break
            except Exception as e:
                logger.error(f"Cycle failed: {e}", exc_info=True)

            try:
                await asyncio.sleep(self.config.poll_interval)
            except asyncio.CancelledError:
                break

        logger.info("Bot stopping...")
        self.shutdown()

    def shutdown(self) -> None:
        """Cancel all orders and stop."""
        self._running = False
        logger.info("Cancelling all orders...")
        self.order_manager.cancel_all()
        logger.info("Shutdown complete")

    def run_once(self) -> dict:
        """Run a single cycle."""
        self.initialize()
        return self.run_cycle()


def main():
    config = Config.from_env()

    errors = config.validate()
    if errors:
        critical = [e for e in errors if "ODDS_API_KEY" in e]
        non_critical = [e for e in errors if "ODDS_API_KEY" not in e]

        if critical:
            logger.error("Configuration errors:")
            for e in errors:
                logger.error(f"  - {e}")
            sys.exit(1)

        if non_critical and not config.dry_run:
            logger.error("Configuration errors (required for live trading):")
            for e in non_critical:
                logger.error(f"  - {e}")
            sys.exit(1)

        for e in non_critical:
            logger.warning(f"  - {e} (ok in dry run)")

    bot = Bot(config)
    bot.initialize()

    def signal_handler(sig, frame):
        logger.info(f"Received signal {sig}, shutting down...")
        bot.shutdown()
        sys.exit(0)

    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)

    if "--once" in sys.argv:
        result = bot.run_cycle()
        print(json.dumps(result, indent=2))
    else:
        asyncio.run(bot.run_loop())


if __name__ == "__main__":
    main()
