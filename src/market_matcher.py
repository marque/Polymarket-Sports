"""Match sportsbook game odds to Polymarket game markets."""

import json
import logging
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone

import requests
from thefuzz import fuzz

# US Eastern timezone offset (UTC-5, or UTC-4 during DST)
# We use a fixed offset as a simple approach - games are always in US timezones
ET = timezone(timedelta(hours=-5))

from .odds_fetcher import SportEvent

logger = logging.getLogger(__name__)

GAMMA_API = "https://gamma-api.polymarket.com"

# Full team name → Polymarket slug abbreviation
NBA_TEAM_ABBREV = {
    "Atlanta Hawks": "atl",
    "Boston Celtics": "bos",
    "Brooklyn Nets": "bkn",
    "Charlotte Hornets": "cha",
    "Chicago Bulls": "chi",
    "Cleveland Cavaliers": "cle",
    "Dallas Mavericks": "dal",
    "Denver Nuggets": "den",
    "Detroit Pistons": "det",
    "Golden State Warriors": "gsw",
    "Houston Rockets": "hou",
    "Indiana Pacers": "ind",
    "Los Angeles Clippers": "lac",
    "Los Angeles Lakers": "lal",
    "Memphis Grizzlies": "mem",
    "Miami Heat": "mia",
    "Milwaukee Bucks": "mil",
    "Minnesota Timberwolves": "min",
    "New Orleans Pelicans": "nop",
    "New York Knicks": "nyk",
    "Oklahoma City Thunder": "okc",
    "Orlando Magic": "orl",
    "Philadelphia 76ers": "phi",
    "Phoenix Suns": "phx",
    "Portland Trail Blazers": "por",
    "Sacramento Kings": "sac",
    "San Antonio Spurs": "sas",
    "Toronto Raptors": "tor",
    "Utah Jazz": "uta",
    "Washington Wizards": "was",
}

NHL_TEAM_ABBREV = {
    "Anaheim Ducks": "ana",
    "Arizona Coyotes": "ari",
    "Boston Bruins": "bos",
    "Buffalo Sabres": "buf",
    "Calgary Flames": "cgy",
    "Carolina Hurricanes": "car",
    "Chicago Blackhawks": "chi",
    "Colorado Avalanche": "col",
    "Columbus Blue Jackets": "cbj",
    "Dallas Stars": "dal",
    "Detroit Red Wings": "det",
    "Edmonton Oilers": "edm",
    "Florida Panthers": "fla",
    "Los Angeles Kings": "la",
    "Minnesota Wild": "min",
    "Montreal Canadiens": "mtl",
    "Nashville Predators": "nsh",
    "New Jersey Devils": "nj",
    "New York Islanders": "nyi",
    "New York Rangers": "nyr",
    "Ottawa Senators": "ott",
    "Philadelphia Flyers": "phi",
    "Pittsburgh Penguins": "pit",
    "San Jose Sharks": "sj",
    "Seattle Kraken": "sea",
    "St. Louis Blues": "stl",
    "St Louis Blues": "stl",
    "Tampa Bay Lightning": "tb",
    "Toronto Maple Leafs": "tor",
    "Utah Hockey Club": "uta",
    "Vancouver Canucks": "van",
    "Vegas Golden Knights": "las",
    "Washington Capitals": "was",
    "Winnipeg Jets": "wpg",
}

# Sport key → (slug prefix, abbreviation map)
SPORT_CONFIG = {
    "basketball_nba": ("nba", NBA_TEAM_ABBREV),
    "icehockey_nhl": ("nhl", NHL_TEAM_ABBREV),
}


@dataclass
class PolymarketGameMarket:
    """Moneyline market for a single game on Polymarket."""

    event_title: str
    event_slug: str
    condition_id: str
    home_team: str
    away_team: str
    home_token_id: str
    away_token_id: str
    home_price: float
    away_price: float
    neg_risk: bool
    game_date: str


@dataclass
class MatchedGame:
    """A sportsbook game matched to its Polymarket moneyline market."""

    sport_event: SportEvent
    poly_market: PolymarketGameMarket
    sportsbook_odds: dict[str, float]


def teams_match(full_name: str, short_name: str) -> bool:
    """Check if a full team name matches a short name."""
    f = full_name.strip().lower()
    s = short_name.strip().lower()
    if f == s:
        return True
    if s in f or f in s:
        return True
    return fuzz.token_sort_ratio(f, s) >= 80


def _build_game_slug(sport_key: str, home_team: str, away_team: str, game_date: str) -> str | None:
    """Build Polymarket event slug from team names and date.

    Slug format: {sport}-{away_abbrev}-{home_abbrev}-YYYY-MM-DD
    """
    config = SPORT_CONFIG.get(sport_key)
    if not config:
        return None

    prefix, abbrev_map = config
    home_abbrev = abbrev_map.get(home_team)
    away_abbrev = abbrev_map.get(away_team)

    if not home_abbrev or not away_abbrev:
        logger.debug(f"No abbreviation for: home={home_team}, away={away_team}")
        return None

    return f"{prefix}-{away_abbrev}-{home_abbrev}-{game_date}"


def _fetch_event_by_slug(slug: str) -> dict | None:
    """Fetch a single event from Gamma API by slug."""
    resp = requests.get(
        f"{GAMMA_API}/events",
        params={"slug": slug},
        timeout=10,
    )
    resp.raise_for_status()
    events = resp.json()
    return events[0] if events else None


def _parse_moneyline(event: dict) -> PolymarketGameMarket | None:
    """Extract the moneyline market from a Polymarket event."""
    slug = event.get("slug", "")
    title = event.get("title", "")

    for m in event.get("markets", []):
        if m.get("sportsMarketType") != "moneyline":
            continue
        if not m.get("active") or m.get("closed"):
            continue

        # These fields may be JSON strings rather than lists
        outcomes = m.get("outcomes", [])
        clob_token_ids = m.get("clobTokenIds", [])
        outcome_prices = m.get("outcomePrices", [])

        if isinstance(outcomes, str):
            outcomes = json.loads(outcomes)
        if isinstance(clob_token_ids, str):
            clob_token_ids = json.loads(clob_token_ids)
        if isinstance(outcome_prices, str):
            outcome_prices = json.loads(outcome_prices)

        if len(outcomes) < 2 or len(clob_token_ids) < 2:
            continue

        try:
            price_0 = float(outcome_prices[0]) if outcome_prices else 0.0
            price_1 = float(outcome_prices[1]) if len(outcome_prices) > 1 else 0.0
        except (ValueError, IndexError):
            price_0, price_1 = 0.0, 0.0

        # Extract date from slug
        parts = slug.split("-")
        game_date = f"{parts[-3]}-{parts[-2]}-{parts[-1]}" if len(parts) >= 4 else ""

        return PolymarketGameMarket(
            event_title=title,
            event_slug=slug,
            condition_id=m.get("conditionId", ""),
            away_team=outcomes[0],
            home_team=outcomes[1],
            away_token_id=clob_token_ids[0],
            home_token_id=clob_token_ids[1],
            away_price=price_0,
            home_price=price_1,
            neg_risk=m.get("negRisk", False),
            game_date=game_date,
        )

    return None


class GameMatcher:
    """Matches sportsbook games to Polymarket game moneyline markets."""

    def __init__(self):
        self._cache: dict[str, PolymarketGameMarket] = {}  # slug → market
        self._cache_time: datetime | None = None
        self._cache_ttl = timedelta(minutes=5)

    def _is_cache_stale(self) -> bool:
        if self._cache_time is None:
            return True
        return datetime.now() - self._cache_time > self._cache_ttl

    def match_game(self, event: SportEvent) -> MatchedGame | None:
        """Match a sportsbook game to its Polymarket moneyline market."""
        # Convert to Eastern time for date — Polymarket uses US dates in slugs
        et_time = event.commence_time.astimezone(ET)
        game_date = et_time.strftime("%Y-%m-%d")
        slug = _build_game_slug(event.sport_key, event.home_team, event.away_team, game_date)

        if not slug:
            logger.debug(f"Could not build slug for {event.away_team} @ {event.home_team}")
            return None

        # Check cache
        poly = self._cache.get(slug)
        if poly is None or self._is_cache_stale():
            gamma_event = _fetch_event_by_slug(slug)
            if not gamma_event:
                logger.debug(f"No Polymarket event for slug: {slug}")
                return None

            poly = _parse_moneyline(gamma_event)
            if not poly:
                logger.debug(f"No active moneyline for: {slug}")
                return None

            self._cache[slug] = poly

        # Get sportsbook odds
        odds = event.get_average_h2h_odds()
        if not odds:
            odds = event.get_consensus_h2h_odds()
        if not odds:
            return None

        return MatchedGame(
            sport_event=event,
            poly_market=poly,
            sportsbook_odds=odds,
        )

    def match_all_games(self, events: list[SportEvent]) -> list[MatchedGame]:
        """Match all sportsbook games to Polymarket markets."""
        matches = []
        for event in events:
            try:
                match = self.match_game(event)
                if match:
                    matches.append(match)
                    logger.info(
                        f"  Matched: {event.away_team} @ {event.home_team} → "
                        f"{match.poly_market.event_title} "
                        f"(poly: {match.poly_market.away_price:.2f}/{match.poly_market.home_price:.2f})"
                    )
                else:
                    logger.debug(f"  No match: {event.away_team} @ {event.home_team}")
            except Exception as e:
                logger.error(f"Error matching {event.away_team} @ {event.home_team}: {e}")

        logger.info(f"Matched {len(matches)}/{len(events)} games")
        self._cache_time = datetime.now()
        return matches
