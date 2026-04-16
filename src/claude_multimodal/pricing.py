"""Cost estimation helpers.

Prices are USD per million tokens, taken from Anthropic's public pricing page
(as of April 2026). Update this table when Anthropic changes pricing or adds
new models.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class ModelPrice:
    """Price per million input / output tokens, in USD."""

    input_per_mtok: float
    output_per_mtok: float


# Keep keys as prefix matches — versioned model names like
# "claude-sonnet-4-20250514" will be matched by the "claude-sonnet-4" prefix.
PRICING: dict[str, ModelPrice] = {
    "claude-opus-4":    ModelPrice(input_per_mtok=15.00, output_per_mtok=75.00),
    "claude-sonnet-4":  ModelPrice(input_per_mtok=3.00,  output_per_mtok=15.00),
    "claude-haiku-4":   ModelPrice(input_per_mtok=0.80,  output_per_mtok=4.00),
    # Back-compat for older model families
    "claude-3-5-sonnet": ModelPrice(input_per_mtok=3.00, output_per_mtok=15.00),
    "claude-3-opus":     ModelPrice(input_per_mtok=15.00, output_per_mtok=75.00),
}


def estimate_cost(model: str, input_tokens: int, output_tokens: int) -> float:
    """Estimate the USD cost of a call given the model and token usage.

    Falls back to Sonnet pricing if the model name is unknown, so you get a
    ballpark rather than a crash.
    """
    price = _lookup_price(model)
    cost = (input_tokens * price.input_per_mtok + output_tokens * price.output_per_mtok) / 1_000_000
    return round(cost, 6)


def _lookup_price(model: str) -> ModelPrice:
    for prefix, price in PRICING.items():
        if model.startswith(prefix):
            return price
    # Default to Sonnet pricing — a safe middle ground for unknown models
    return PRICING["claude-sonnet-4"]
