# Polymarket Sports Bot

Automatically mirrors sportsbook odds onto Polymarket game moneyline markets.

## What It Does

1. **Fetches odds** from DraftKings, FanDuel, bet365 via The Odds API
2. **Calculates fair prices** by removing bookmaker vig (overround)
3. **Matches games** to Polymarket events using predictable slug patterns
4. **Places BUY limit orders** on both sides of each moneyline at fair_price - spread
5. **Monitors continuously** and updates orders when odds shift beyond threshold

## Quick Start

```bash
# Clone and setup
git clone https://github.com/YOUR_USERNAME/Polymarket-Sports.git
cd Polymarket-Sports
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# Configure
cp .env.example .env
# Edit .env with your API keys and settings

# Run once (test)
python3 -m src.main --once

# Run continuously
python3 -m src.main
```

## Configuration

| Variable | Description |
|----------|-------------|
| `ODDS_API_KEY` | From [The Odds API](https://the-odds-api.com) (free tier: 500 credits/month) |
| `POLYMARKET_PRIVATE_KEY` | Your wallet private key (from Polymarket settings) |
| `POLYMARKET_FUNDER_ADDRESS` | Your proxy wallet address |
| `POLYMARKET_SIGNATURE_TYPE` | `0` for EOA wallet, `1` for email login |
| `SPORTS` | Comma-separated sport keys (e.g., `basketball_nba`) |
| `ORDER_SIZE` | USDC per order side (default: 5.0) |
| `MAX_EXPOSURE` | Maximum total position (default: 100.0) |
| `SPREAD` | Edge to capture on each side (default: 0.02 = 2 cents) |
| `DRY_RUN` | Set to `false` for live trading |

## How It Works

### Odds Conversion
```
Sportsbook: Rockets -168 / Hornets +142
→ Implied: 62.7% / 41.4% (sum = 104.1% due to vig)
→ Fair: 60.2% / 39.8% (normalized, no vig)
→ Polymarket prices: $0.60 / $0.40
→ Bids placed at: $0.58 / $0.38 (fair - spread)
```

### Market Matching
Games are matched by constructing Polymarket event slugs directly:
```
The Odds API: Charlotte Hornets @ Houston Rockets, 2026-02-05
→ Slug: nba-cha-hou-2026-02-05
→ Gamma API: GET /events?slug=nba-cha-hou-2026-02-05
```

This is much faster than paginating through thousands of events.

## Supported Sports

- NBA (`basketball_nba`)
- NHL (`icehockey_nhl`) - abbreviation map included

Adding more sports requires adding team abbreviations to `market_matcher.py`.

## Architecture

```
src/
├── config.py           # Environment variables and validation
├── odds_fetcher.py     # The Odds API client (h2h moneylines)
├── odds_converter.py   # American odds → fair probability
├── market_matcher.py   # Slug-based Polymarket lookup
├── order_manager.py    # Order placement and tracking
├── polymarket_client.py # CLOB API wrapper
└── main.py             # Bot loop with graceful shutdown
```

## Risks

- **Market risk**: If a team wins, you profit on that side but lose on the other
- **Execution risk**: Orders may not fill if market moves away
- **API limits**: The Odds API has 500 credits/month on free tier
- **Smart contract risk**: Polymarket runs on Polygon

## License

MIT
