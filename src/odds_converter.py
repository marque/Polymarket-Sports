"""Convert between odds formats and compute fair probabilities."""


def american_to_implied_prob(american_odds: int | float) -> float:
    """Convert American odds to implied probability (0-1).

    Examples:
        -300 → 0.75 (favorite)
        +300 → 0.25 (underdog)
        -110 → 0.5238
    """
    if american_odds < 0:
        return abs(american_odds) / (abs(american_odds) + 100)
    else:
        return 100 / (american_odds + 100)


def decimal_to_implied_prob(decimal_odds: float) -> float:
    """Convert decimal odds to implied probability (0-1).

    Example: 2.50 → 0.40
    """
    if decimal_odds <= 0:
        raise ValueError(f"Decimal odds must be positive, got {decimal_odds}")
    return 1.0 / decimal_odds


def remove_vig(probabilities: list[float]) -> list[float]:
    """Remove the bookmaker's vig by normalizing probabilities to sum to 1.0.

    Sportsbook implied probabilities typically sum to 1.03-1.10 (the overround).
    This normalizes them to sum to exactly 1.0 (fair probabilities).

    Args:
        probabilities: List of implied probabilities (e.g., [0.60, 0.435])

    Returns:
        List of fair probabilities summing to 1.0 (e.g., [0.580, 0.420])
    """
    total = sum(probabilities)
    if total == 0:
        raise ValueError("Probabilities sum to zero")
    return [p / total for p in probabilities]


def prob_to_polymarket_price(probability: float) -> float:
    """Convert a fair probability to a Polymarket price (0.00 - 1.00).

    Polymarket prices are in dollars: $0.01 to $0.99.
    A price of $0.60 means you pay 60 cents for a share that pays $1 if YES.
    """
    return round(max(0.01, min(0.99, probability)), 2)


def american_odds_to_fair_prices(
    home_odds: int | float, away_odds: int | float
) -> dict[str, float]:
    """Full pipeline: American odds for a 2-way market → fair Polymarket prices.

    Args:
        home_odds: American odds for home team (e.g., -150)
        away_odds: American odds for away team (e.g., +130)

    Returns:
        Dict with 'home' and 'away' fair Polymarket prices
    """
    home_implied = american_to_implied_prob(home_odds)
    away_implied = american_to_implied_prob(away_odds)

    fair_home, fair_away = remove_vig([home_implied, away_implied])

    return {
        "home": prob_to_polymarket_price(fair_home),
        "away": prob_to_polymarket_price(fair_away),
    }


def compute_spread_prices(
    fair_price: float, spread: float
) -> dict[str, float]:
    """Compute bid and ask prices around a fair price with a spread.

    Args:
        fair_price: The fair probability/price (0-1)
        spread: Half-spread to add on each side (e.g., 0.02)

    Returns:
        Dict with 'bid' (buy YES) and 'ask' (sell YES) prices
    """
    bid = round(max(0.01, fair_price - spread), 2)
    ask = round(min(0.99, fair_price + spread), 2)
    return {"bid": bid, "ask": ask}
