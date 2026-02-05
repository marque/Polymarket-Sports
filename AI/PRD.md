# Polymarket Sports Odds Mirror Bot - PRD

## Executive Summary
A Python bot that mirrors mainstream sportsbook odds onto Polymarket sports markets. It polls The Odds API for real-time odds from Bet365/DraftKings/FanDuel, converts them to fair probabilities, matches them to Polymarket markets, and places/updates limit orders automatically.

## Goals
1. Automatically provide liquidity on Polymarket sports markets using sportsbook odds as pricing oracle
2. React to odds shifts by cancelling stale orders and placing updated ones
3. Run continuously with safety limits (max exposure, dry run mode)

## Requirements

### Functional
- Poll The Odds API for h2h odds across NFL, NBA, MLB, NHL
- Convert American odds to fair Polymarket prices (remove vig)
- Match sportsbook events to Polymarket markets (fuzzy team name + time matching)
- Place two-sided limit orders (bid/ask) with configurable spread
- Cancel and replace orders when odds shift beyond threshold
- Enforce max exposure limits
- Support dry run mode for testing

### Non-Functional
- Poll interval: configurable (default 60s)
- Graceful shutdown: cancel all orders on SIGINT/SIGTERM
- All config via .env file
- Structured logging

## Tech Stack
- **Language:** Python 3.11+
- **Polymarket SDK:** py-clob-client (official)
- **Odds Source:** The Odds API (REST, $0-$59/mo)
- **Matching:** thefuzz (fuzzy string matching)
- **Config:** python-dotenv

## Architecture
```
The Odds API → OddsFetcher → MarketMatcher → OrderManager → Polymarket CLOB
                                    ↑
                          PolymarketClient (Gamma API for market discovery)
```

### Modules
| Module | Responsibility |
|--------|---------------|
| `config.py` | Load .env, validate, provide defaults |
| `odds_converter.py` | Odds math: American→probability, vig removal, spread calc |
| `odds_fetcher.py` | The Odds API client, event parsing |
| `polymarket_client.py` | CLOB wrapper + Gamma API market discovery |
| `market_matcher.py` | Fuzzy match sportsbook events → Polymarket markets |
| `order_manager.py` | Order lifecycle: track, place, cancel, enforce limits |
| `main.py` | Bot loop, signal handling, CLI |

## Milestones
1. **MVP** - All modules working, dry run tested ← Current
2. **Live testing** - Small orders ($1-5) on real Polymarket markets
3. **Monitoring** - Dashboard, alerts, P&L tracking
4. **Enhancements** - WebSocket for faster updates, multi-market support (spreads/totals), custom position logic

## Risks
- No Polymarket testnet (real money only)
- Market matching may miss or mismatch events
- The Odds API has 40-60s update latency (not true real-time)
