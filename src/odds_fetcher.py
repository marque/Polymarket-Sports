"""Fetch live sports odds from The Odds API - supports both game and futures odds."""

import logging
from dataclasses import dataclass, field
from datetime import datetime

import requests

from .config import Config

logger = logging.getLogger(__name__)

# Map sport keys to their futures/outrights equivalents on The Odds API
FUTURES_SPORT_MAP = {
    "americanfootball_nfl": "americanfootball_nfl_super_bowl_winner",
    "basketball_nba": "basketball_nba_championship_winner",
    "icehockey_nhl": "icehockey_nhl_championship_winner",
    "baseball_mlb": "baseball_mlb_world_series_winner",
    "soccer_epl": "soccer_epl_winner",
}


@dataclass
class FuturesOutcome:
    """A single team/outcome in a futures market."""

    name: str  # Team name (e.g., "Oklahoma City Thunder")
    american_odds: float  # American odds (e.g., +140, -200)


@dataclass
class FuturesBookmaker:
    """One bookmaker's futures odds for all teams."""

    key: str
    title: str
    last_update: str
    outcomes: list[FuturesOutcome]


@dataclass
class FuturesMarket:
    """A futures/outrights market (e.g., NBA Championship Winner)."""

    sport_key: str  # Original sport key (e.g., "basketball_nba")
    futures_key: str  # Futures sport key (e.g., "basketball_nba_championship_winner")
    title: str
    bookmakers: list[FuturesBookmaker]

    def get_consensus_odds(
        self, preferred_books: list[str] | None = None
    ) -> dict[str, float]:
        """Get best available odds for each team.

        Prefers specified bookmakers. Returns {team_name: american_odds}.
        """
        # Try preferred bookmakers first
        if preferred_books:
            for book in self.bookmakers:
                if book.key in preferred_books:
                    return {o.name: o.american_odds for o in book.outcomes}

        # Fall back to first bookmaker
        if self.bookmakers:
            return {o.name: o.american_odds for o in self.bookmakers[0].outcomes}

        return {}

    def get_average_odds(self) -> dict[str, float]:
        """Average odds across all bookmakers for each team."""
        all_odds: dict[str, list[float]] = {}
        for book in self.bookmakers:
            for outcome in book.outcomes:
                all_odds.setdefault(outcome.name, []).append(outcome.american_odds)

        return {name: sum(odds) / len(odds) for name, odds in all_odds.items()}


# Keep the game-level types for potential future use
@dataclass
class Outcome:
    name: str
    price: int | float
    point: float | None = None


@dataclass
class Market:
    key: str
    outcomes: list[Outcome]


@dataclass
class BookmakerOdds:
    key: str
    title: str
    last_update: str
    markets: list[Market]


@dataclass
class SportEvent:
    id: str
    sport_key: str
    sport_title: str
    commence_time: datetime
    home_team: str
    away_team: str
    bookmakers: list[BookmakerOdds]

    @property
    def is_upcoming(self) -> bool:
        return self.commence_time > datetime.now(self.commence_time.tzinfo)

    def get_consensus_h2h_odds(
        self, preferred_books: list[str] | None = None
    ) -> dict[str, float] | None:
        if preferred_books:
            for book in self.bookmakers:
                if book.key in preferred_books:
                    for market in book.markets:
                        if market.key == "h2h" and len(market.outcomes) >= 2:
                            return {o.name: o.price for o in market.outcomes}
        for book in self.bookmakers:
            for market in book.markets:
                if market.key == "h2h" and len(market.outcomes) >= 2:
                    return {o.name: o.price for o in market.outcomes}
        return None

    def get_average_h2h_odds(self) -> dict[str, float] | None:
        all_odds: dict[str, list[float]] = {}
        for book in self.bookmakers:
            for market in book.markets:
                if market.key == "h2h":
                    for outcome in market.outcomes:
                        all_odds.setdefault(outcome.name, []).append(outcome.price)
        if not all_odds:
            return None
        return {name: sum(odds) / len(odds) for name, odds in all_odds.items()}


class OddsFetcher:
    """Client for The Odds API."""

    def __init__(self, config: Config):
        self.api_key = config.odds_api_key
        self.base_url = config.odds_api_base_url
        self.sports = config.sports
        self.bookmakers = config.bookmakers
        self._credits_remaining: int | None = None
        self._credits_used: int | None = None

    @property
    def credits_remaining(self) -> int | None:
        return self._credits_remaining

    def _track_credits(self, response: requests.Response) -> None:
        remaining = response.headers.get("x-requests-remaining")
        used = response.headers.get("x-requests-used")
        if remaining is not None:
            self._credits_remaining = int(remaining)
        if used is not None:
            self._credits_used = int(used)
            logger.info(
                f"Odds API credits: {self._credits_used} used, "
                f"{self._credits_remaining} remaining"
            )

    def get_sports(self) -> list[dict]:
        """List all available sports (free endpoint)."""
        resp = requests.get(
            f"{self.base_url}/sports",
            params={"api_key": self.api_key},
            timeout=10,
        )
        resp.raise_for_status()
        return resp.json()

    # === Futures/Outrights ===

    def get_futures_odds(self, sport_key: str) -> FuturesMarket | None:
        """Fetch futures/outrights odds for a sport.

        Args:
            sport_key: Base sport key (e.g., "basketball_nba")

        Returns:
            FuturesMarket with all teams and their odds, or None if not available.
        """
        futures_key = FUTURES_SPORT_MAP.get(sport_key)
        if not futures_key:
            logger.warning(f"No futures market mapping for {sport_key}")
            return None

        params = {
            "api_key": self.api_key,
            "regions": "us,uk",
            "markets": "outrights",
            "oddsFormat": "american",
        }

        resp = requests.get(
            f"{self.base_url}/sports/{futures_key}/odds",
            params=params,
            timeout=15,
        )

        if resp.status_code == 404:
            logger.info(f"No futures market found for {futures_key}")
            return None

        resp.raise_for_status()
        self._track_credits(resp)

        data = resp.json()
        if not data:
            return None

        # Futures typically return a single "event" with all teams
        event = data[0]
        bookmakers = []
        for bm in event.get("bookmakers", []):
            outcomes = []
            for mkt in bm.get("markets", []):
                if mkt.get("key") == "outrights":
                    for o in mkt.get("outcomes", []):
                        outcomes.append(
                            FuturesOutcome(
                                name=o["name"],
                                american_odds=o["price"],
                            )
                        )
            if outcomes:
                bookmakers.append(
                    FuturesBookmaker(
                        key=bm["key"],
                        title=bm["title"],
                        last_update=bm.get("last_update", ""),
                        outcomes=outcomes,
                    )
                )

        return FuturesMarket(
            sport_key=sport_key,
            futures_key=futures_key,
            title=event.get("sport_title", futures_key),
            bookmakers=bookmakers,
        )

    def get_all_futures(self) -> list[FuturesMarket]:
        """Fetch futures odds for all configured sports."""
        futures = []
        for sport in self.sports:
            try:
                market = self.get_futures_odds(sport)
                if market:
                    n_teams = len(market.bookmakers[0].outcomes) if market.bookmakers else 0
                    logger.info(
                        f"Fetched futures for {sport}: "
                        f"{n_teams} teams, {len(market.bookmakers)} bookmakers"
                    )
                    futures.append(market)
            except requests.RequestException as e:
                logger.error(f"Failed to fetch futures for {sport}: {e}")
        return futures

    # === Game-level odds (kept for future use) ===

    def get_odds(self, sport: str) -> list[SportEvent]:
        """Fetch current game-level odds for a sport."""
        params = {
            "api_key": self.api_key,
            "regions": "us,uk",
            "markets": "h2h",
            "oddsFormat": "american",
            "dateFormat": "iso",
        }
        if self.bookmakers:
            params["bookmakers"] = ",".join(self.bookmakers)

        resp = requests.get(
            f"{self.base_url}/sports/{sport}/odds",
            params=params,
            timeout=15,
        )
        resp.raise_for_status()
        self._track_credits(resp)
        return [self._parse_event(e) for e in resp.json()]

    def get_all_odds(self) -> list[SportEvent]:
        """Fetch game-level odds for all configured sports."""
        all_events = []
        for sport in self.sports:
            try:
                events = self.get_odds(sport)
                logger.info(f"Fetched {len(events)} events for {sport}")
                all_events.extend(events)
            except requests.RequestException as e:
                logger.error(f"Failed to fetch odds for {sport}: {e}")
        return all_events

    def _parse_event(self, data: dict) -> SportEvent:
        bookmakers = []
        for bm in data.get("bookmakers", []):
            markets = []
            for mkt in bm.get("markets", []):
                outcomes = [
                    Outcome(name=o["name"], price=o["price"], point=o.get("point"))
                    for o in mkt.get("outcomes", [])
                ]
                markets.append(Market(key=mkt["key"], outcomes=outcomes))
            bookmakers.append(
                BookmakerOdds(
                    key=bm["key"],
                    title=bm["title"],
                    last_update=bm.get("last_update", ""),
                    markets=markets,
                )
            )
        return SportEvent(
            id=data["id"],
            sport_key=data["sport_key"],
            sport_title=data["sport_title"],
            commence_time=datetime.fromisoformat(data["commence_time"]),
            home_team=data["home_team"],
            away_team=data["away_team"],
            bookmakers=bookmakers,
        )
