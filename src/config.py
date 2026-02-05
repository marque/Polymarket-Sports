"""Configuration management - loads from .env and provides defaults."""

import os
from dataclasses import dataclass, field
from dotenv import load_dotenv

load_dotenv()


@dataclass
class Config:
    # The Odds API
    odds_api_key: str = ""
    odds_api_base_url: str = "https://api.the-odds-api.com/v4"

    # Polymarket
    polymarket_host: str = "https://clob.polymarket.com"
    polymarket_chain_id: int = 137
    private_key: str = ""
    funder_address: str = ""
    signature_type: int = 0  # 0=EOA, 1=POLY_PROXY (email login), 2=GNOSIS_SAFE
    api_key: str = ""
    api_secret: str = ""
    api_passphrase: str = ""

    # Bot settings
    sports: list[str] = field(default_factory=list)
    bookmakers: list[str] = field(default_factory=list)
    poll_interval: int = 60
    order_size: float = 5.0
    max_exposure: float = 100.0
    min_price_delta: float = 0.02
    spread: float = 0.02
    dry_run: bool = True

    @classmethod
    def from_env(cls) -> "Config":
        sports_str = os.getenv("SPORTS", "americanfootball_nfl,basketball_nba")
        bookmakers_str = os.getenv("BOOKMAKERS", "bet365,draftkings,fanduel")

        return cls(
            odds_api_key=os.getenv("ODDS_API_KEY", ""),
            private_key=os.getenv("POLYMARKET_PRIVATE_KEY", ""),
            funder_address=os.getenv("POLYMARKET_FUNDER_ADDRESS", ""),
            signature_type=int(os.getenv("POLYMARKET_SIGNATURE_TYPE", "0")),
            api_key=os.getenv("POLYMARKET_API_KEY", ""),
            api_secret=os.getenv("POLYMARKET_API_SECRET", ""),
            api_passphrase=os.getenv("POLYMARKET_API_PASSPHRASE", ""),
            sports=[s.strip() for s in sports_str.split(",") if s.strip()],
            bookmakers=[b.strip() for b in bookmakers_str.split(",") if b.strip()],
            poll_interval=int(os.getenv("POLL_INTERVAL", "60")),
            order_size=float(os.getenv("ORDER_SIZE", "5.0")),
            max_exposure=float(os.getenv("MAX_EXPOSURE", "100.0")),
            min_price_delta=float(os.getenv("MIN_PRICE_DELTA", "0.02")),
            spread=float(os.getenv("SPREAD", "0.02")),
            dry_run=os.getenv("DRY_RUN", "true").lower() == "true",
        )

    def validate(self) -> list[str]:
        """Return list of validation errors, empty if valid."""
        errors = []
        if not self.odds_api_key:
            errors.append("ODDS_API_KEY is required")
        if not self.private_key:
            errors.append("POLYMARKET_PRIVATE_KEY is required")
        if not self.funder_address:
            errors.append("POLYMARKET_FUNDER_ADDRESS is required")
        if not self.sports:
            errors.append("At least one sport must be configured")
        if self.order_size <= 0:
            errors.append("ORDER_SIZE must be positive")
        if self.max_exposure <= 0:
            errors.append("MAX_EXPOSURE must be positive")
        return errors
