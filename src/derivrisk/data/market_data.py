"""Market data models representing underlying spots, rates, and yields."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from derivrisk.data.validators import (
    validate_dividend_yield,
    validate_rate,
    validate_spot,
)


@dataclass(frozen=True)
class MarketData:
    """Immutable market data container holding spot, rate, yield, and curve data.

    All numerical fields are validated at construction to ensure domain validity
    (e.g., spot > 0, finite rates and yields). Rates and yields are configurable
    inputs, avoiding hardcoded assumptions.

    Attributes:
        spot: Underlying asset price S (must be finite and > 0).
        rate: Risk-free interest rate r (must be finite, flat rate for Milestone 1).
        dividend_yield: Continuous dividend yield q (must be finite).
        discount_curve: Optional discount curve placeholder.
    """

    spot: float
    rate: float
    dividend_yield: float
    discount_curve: Any | None = None

    def __post_init__(self) -> None:
        """Validate all market data inputs upon creation."""
        object.__setattr__(self, "spot", float(self.spot))
        object.__setattr__(self, "rate", float(self.rate))
        object.__setattr__(self, "dividend_yield", float(self.dividend_yield))

        validate_spot(self.spot)
        validate_rate(self.rate)
        validate_dividend_yield(self.dividend_yield)
