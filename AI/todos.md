# Todos

## Milestone 1: MVP

- ✅ Project setup (structure, deps, .env.example, .gitignore)
- ✅ `odds_converter.py` - Odds math (American→prob, vig removal, spread calc)
- ✅ `odds_fetcher.py` - The Odds API client
- ✅ `polymarket_client.py` - CLOB wrapper + Gamma API
- ✅ `market_matcher.py` - Fuzzy match events→markets
- ✅ `order_manager.py` - Order lifecycle management
- ✅ `main.py` - Bot loop + config
- ✅ Unit tests for odds_converter
- 🔄 Run tests and verify dry run mode works
  - **Status:** Need to run pytest and test dry run
  - **Next:** `python -m src.main --once` in dry run mode

## Milestone 2: Live Testing
- ⬜ Get The Odds API key (free tier)
- ⬜ Set up Polymarket wallet + fund with USDC on Polygon
- ⬜ Generate Polymarket API credentials
- ⬜ Test with $1-5 orders on a real game
- ⬜ Verify cancel/replace cycle works

## Milestone 3: Monitoring & Safety
- ⬜ Add P&L tracking
- ⬜ Add status dashboard (terminal or web)
- ⬜ Add alerting for errors/exposure limits
- ⬜ Add position reconciliation (compare expected vs actual)

## Milestone 4: Enhancements
- ⬜ WebSocket for real-time odds (Odds-API.io)
- ⬜ Support spreads and totals (not just h2h)
- ⬜ Custom position/edge logic (user's own model)
- ⬜ Multi-event market making (futures markets)
