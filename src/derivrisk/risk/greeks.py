"""Analytical Black-Scholes Greeks with continuous dividend yield.

Conventions:
- delta = dV/dS; gamma = d2V/dS2
- vega = dV/dsigma per 1.0 unit of volatility (not per vol point)
- theta = dV/dt with calendar time t, so theta = -dV/dT, per year
- rho = dV/dr per 1.0 unit of rate

Closed forms (d1, d2 as in Milestone 1; n = standard normal density; N = CDF):
- delta call = exp(-qT) N(d1); delta put = -exp(-qT) N(-d1)
- gamma = exp(-qT) n(d1) / (S sigma sqrt(T))
- vega = S exp(-qT) n(d1) sqrt(T)
- theta call = -S exp(-qT) n(d1) sigma / (2 sqrt(T))
               - r K exp(-rT) N(d2) + q S exp(-qT) N(d1)
- theta put = -S exp(-qT) n(d1) sigma / (2 sqrt(T))
              + r K exp(-rT) N(-d2) - q S exp(-qT) N(-d1)
- rho call = K T exp(-rT) N(d2); rho put = -K T exp(-rT) N(-d2)
"""

from __future__ import annotations

import math
from typing import TypedDict

from scipy.stats import norm

from derivrisk.data.validators import (
    validate_dividend_yield,
    validate_option_type,
    validate_rate,
    validate_spot,
    validate_strike,
    validate_time_to_expiry,
    validate_volatility,
)


class GreeksResult(TypedDict):
    """Dictionary containing all five primary option Greeks."""

    delta: float
    gamma: float
    vega: float
    theta: float
    rho: float


def _validate_inputs(
    spot: float,
    strike: float,
    time_to_expiry: float,
    rate: float,
    dividend_yield: float,
    volatility: float,
    option_type: str,
) -> None:
    """Validate scalar inputs for Greek functions."""
    validate_spot(spot)
    validate_strike(strike)
    validate_time_to_expiry(time_to_expiry)
    validate_rate(rate)
    validate_dividend_yield(dividend_yield)
    validate_volatility(volatility)
    validate_option_type(option_type)


def black_scholes_delta(
    spot: float,
    strike: float,
    time_to_expiry: float,
    rate: float,
    dividend_yield: float,
    volatility: float,
    option_type: str,
) -> float:
    r"""Compute analytical Black-Scholes delta :math:`\frac{\partial V}{\partial S}`.

    Formulas:
        - Call: :math:`\Delta_c = e^{-q T} N(d_1)`
        - Put: :math:`\Delta_p = -e^{-q T} N(-d_1)`
    """
    _validate_inputs(
        spot, strike, time_to_expiry, rate, dividend_yield, volatility, option_type
    )
    sqrt_t = math.sqrt(time_to_expiry)
    d1 = (
        math.log(spot / strike)
        + (rate - dividend_yield + 0.5 * volatility * volatility) * time_to_expiry
    ) / (volatility * sqrt_t)

    disc_q = math.exp(-dividend_yield * time_to_expiry)
    if option_type == "call":
        return float(disc_q * norm.cdf(d1))
    return float(-disc_q * norm.cdf(-d1))


def black_scholes_gamma(
    spot: float,
    strike: float,
    time_to_expiry: float,
    rate: float,
    dividend_yield: float,
    volatility: float,
    option_type: str = "call",
) -> float:
    r"""Compute analytical Black-Scholes gamma.

    Formula:
        :math:`\Gamma = \frac{e^{-q T} n(d_1)}{S \sigma \sqrt{T}}`
    Identical for call and put options.
    """
    _validate_inputs(
        spot, strike, time_to_expiry, rate, dividend_yield, volatility, option_type
    )
    sqrt_t = math.sqrt(time_to_expiry)
    d1 = (
        math.log(spot / strike)
        + (rate - dividend_yield + 0.5 * volatility * volatility) * time_to_expiry
    ) / (volatility * sqrt_t)

    disc_q = math.exp(-dividend_yield * time_to_expiry)
    n_d1 = norm.pdf(d1)
    return float(disc_q * n_d1 / (spot * volatility * sqrt_t))


def black_scholes_vega(
    spot: float,
    strike: float,
    time_to_expiry: float,
    rate: float,
    dividend_yield: float,
    volatility: float,
    option_type: str = "call",
) -> float:
    r"""Compute analytical Black-Scholes vega.

    Formula:
        :math:`\nu = S e^{-q T} n(d_1) \sqrt{T}`
    Expressed per 1.0 unit of volatility (not per volatility point).
    Identical for call and put options.
    """
    _validate_inputs(
        spot, strike, time_to_expiry, rate, dividend_yield, volatility, option_type
    )
    sqrt_t = math.sqrt(time_to_expiry)
    d1 = (
        math.log(spot / strike)
        + (rate - dividend_yield + 0.5 * volatility * volatility) * time_to_expiry
    ) / (volatility * sqrt_t)

    disc_q = math.exp(-dividend_yield * time_to_expiry)
    n_d1 = norm.pdf(d1)
    return float(spot * disc_q * n_d1 * sqrt_t)


def black_scholes_theta(
    spot: float,
    strike: float,
    time_to_expiry: float,
    rate: float,
    dividend_yield: float,
    volatility: float,
    option_type: str,
) -> float:
    r"""Compute analytical Black-Scholes theta (dV/dt = -dV/dT per year).

    Formulas:
        - Call:
          -S e^{-qT} n(d1) sigma / (2 sqrt(T)) - r K e^{-rT} N(d2) + q S e^{-qT} N(d1)
        - Put:
          -S e^{-qT} n(d1) sigma / (2 sqrt(T)) + r K e^{-rT} N(-d2) - q S e^{-qT} N(-d1)
    """
    _validate_inputs(
        spot, strike, time_to_expiry, rate, dividend_yield, volatility, option_type
    )
    sqrt_t = math.sqrt(time_to_expiry)
    d1 = (
        math.log(spot / strike)
        + (rate - dividend_yield + 0.5 * volatility * volatility) * time_to_expiry
    ) / (volatility * sqrt_t)
    d2 = d1 - volatility * sqrt_t

    disc_q = math.exp(-dividend_yield * time_to_expiry)
    disc_r = math.exp(-rate * time_to_expiry)
    n_d1 = norm.pdf(d1)

    decay = -(spot * disc_q * n_d1 * volatility) / (2.0 * sqrt_t)
    if option_type == "call":
        return float(
            decay
            - rate * strike * disc_r * norm.cdf(d2)
            + dividend_yield * spot * disc_q * norm.cdf(d1)
        )
    return float(
        decay
        + rate * strike * disc_r * norm.cdf(-d2)
        - dividend_yield * spot * disc_q * norm.cdf(-d1)
    )


def black_scholes_rho(
    spot: float,
    strike: float,
    time_to_expiry: float,
    rate: float,
    dividend_yield: float,
    volatility: float,
    option_type: str,
) -> float:
    r"""Compute analytical Black-Scholes rho :math:`\frac{\partial V}{\partial r}`.

    Formulas:
        - Call: :math:`\rho_c = K T e^{-r T} N(d_2)`
        - Put: :math:`\rho_p = -K T e^{-r T} N(-d_2)`
    Expressed per 1.0 unit of interest rate.
    """
    _validate_inputs(
        spot, strike, time_to_expiry, rate, dividend_yield, volatility, option_type
    )
    sqrt_t = math.sqrt(time_to_expiry)
    d1 = (
        math.log(spot / strike)
        + (rate - dividend_yield + 0.5 * volatility * volatility) * time_to_expiry
    ) / (volatility * sqrt_t)
    d2 = d1 - volatility * sqrt_t

    disc_r = math.exp(-rate * time_to_expiry)
    if option_type == "call":
        return float(strike * time_to_expiry * disc_r * norm.cdf(d2))
    return float(-strike * time_to_expiry * disc_r * norm.cdf(-d2))


def black_scholes_greeks(
    spot: float,
    strike: float,
    time_to_expiry: float,
    rate: float,
    dividend_yield: float,
    volatility: float,
    option_type: str,
) -> GreeksResult:
    """Compute all analytical Black-Scholes Greeks simultaneously."""
    return GreeksResult(
        delta=black_scholes_delta(
            spot, strike, time_to_expiry, rate, dividend_yield, volatility, option_type
        ),
        gamma=black_scholes_gamma(
            spot, strike, time_to_expiry, rate, dividend_yield, volatility, option_type
        ),
        vega=black_scholes_vega(
            spot, strike, time_to_expiry, rate, dividend_yield, volatility, option_type
        ),
        theta=black_scholes_theta(
            spot, strike, time_to_expiry, rate, dividend_yield, volatility, option_type
        ),
        rho=black_scholes_rho(
            spot, strike, time_to_expiry, rate, dividend_yield, volatility, option_type
        ),
    )
