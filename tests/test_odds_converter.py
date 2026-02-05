"""Tests for odds conversion utilities."""

import pytest
from src.odds_converter import (
    american_to_implied_prob,
    compute_spread_prices,
    decimal_to_implied_prob,
    remove_vig,
    american_odds_to_fair_prices,
    prob_to_polymarket_price,
)


class TestAmericanToImpliedProb:
    def test_heavy_favorite(self):
        # -300 → 75%
        assert abs(american_to_implied_prob(-300) - 0.75) < 0.001

    def test_underdog(self):
        # +300 → 25%
        assert abs(american_to_implied_prob(300) - 0.25) < 0.001

    def test_standard_vig_line(self):
        # -110 → ~52.38%
        assert abs(american_to_implied_prob(-110) - 0.5238) < 0.001

    def test_even_money(self):
        # +100 → 50%
        assert abs(american_to_implied_prob(100) - 0.50) < 0.001

    def test_huge_favorite(self):
        # -1000 → ~90.9%
        assert abs(american_to_implied_prob(-1000) - 0.9091) < 0.001


class TestDecimalToImpliedProb:
    def test_even(self):
        assert abs(decimal_to_implied_prob(2.0) - 0.50) < 0.001

    def test_favorite(self):
        assert abs(decimal_to_implied_prob(1.33) - 0.7519) < 0.001

    def test_underdog(self):
        assert abs(decimal_to_implied_prob(4.0) - 0.25) < 0.001

    def test_invalid(self):
        with pytest.raises(ValueError):
            decimal_to_implied_prob(0)


class TestRemoveVig:
    def test_standard_vig(self):
        # -110/-110 → implied ~52.38% each, sum ~104.76%
        probs = [0.5238, 0.5238]
        fair = remove_vig(probs)
        assert abs(sum(fair) - 1.0) < 0.001
        assert abs(fair[0] - 0.50) < 0.01

    def test_asymmetric(self):
        # -150/+130 → implied 60%/43.5%, sum 103.5%
        probs = [0.60, 0.435]
        fair = remove_vig(probs)
        assert abs(sum(fair) - 1.0) < 0.001
        assert fair[0] > fair[1]

    def test_already_fair(self):
        probs = [0.60, 0.40]
        fair = remove_vig(probs)
        assert abs(fair[0] - 0.60) < 0.001
        assert abs(fair[1] - 0.40) < 0.001


class TestAmericanOddsToFairPrices:
    def test_standard_line(self):
        prices = american_odds_to_fair_prices(-150, 130)
        assert prices["home"] > prices["away"]
        assert abs(prices["home"] + prices["away"] - 1.0) < 0.02  # tick rounding

    def test_even_line(self):
        prices = american_odds_to_fair_prices(-110, -110)
        assert abs(prices["home"] - 0.50) < 0.02
        assert abs(prices["away"] - 0.50) < 0.02

    def test_heavy_favorite(self):
        prices = american_odds_to_fair_prices(-500, 350)
        assert prices["home"] > 0.75
        assert prices["away"] < 0.25


class TestComputeSpreadPrices:
    def test_normal_spread(self):
        result = compute_spread_prices(0.60, 0.02)
        assert result["bid"] == 0.58
        assert result["ask"] == 0.62

    def test_spread_capped_at_bounds(self):
        result = compute_spread_prices(0.99, 0.02)
        assert result["ask"] == 0.99  # capped
        assert result["bid"] == 0.97

        result = compute_spread_prices(0.01, 0.02)
        assert result["bid"] == 0.01  # capped
        assert result["ask"] == 0.03


class TestProbToPolymarketPrice:
    def test_normal(self):
        assert prob_to_polymarket_price(0.65) == 0.65

    def test_rounds(self):
        assert prob_to_polymarket_price(0.6549) == 0.65

    def test_clamps_low(self):
        assert prob_to_polymarket_price(0.001) == 0.01

    def test_clamps_high(self):
        assert prob_to_polymarket_price(0.999) == 0.99
