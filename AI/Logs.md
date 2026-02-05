# Project Logs

## 2026-02-05 - Project Initialized: Polymarket Sports Odds Mirror Bot
**Context:** New project - build a bot to mirror sportsbook odds onto Polymarket sports markets.
**Decision:** Use The Odds API (free→$59/mo) + py-clob-client for Polymarket CLOB interaction.
**Rationale:** The Odds API covers Bet365 + 40 books with simple REST API. py-clob-client is the official Polymarket SDK.
**Changes:**
- Created full project structure with 6 core modules
- `odds_converter.py`: American odds → fair probability → Polymarket price
- `odds_fetcher.py`: The Odds API polling client
- `polymarket_client.py`: CLOB + Gamma API wrapper
- `market_matcher.py`: Fuzzy event-to-market matching (thefuzz)
- `order_manager.py`: Order lifecycle with exposure limits
- `main.py`: Async bot loop with graceful shutdown
- Unit tests for odds converter
**Testing:** Pending - need to run pytest + dry run test

---
