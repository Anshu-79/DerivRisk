"""Finite-difference Greeks via 5-point central-difference stencils.

Conventions:
- delta = dV/dS; gamma = d2V/dS2
- vega = dV/dsigma per 1.0 unit of volatility (not per vol point)
- theta = dV/dt with calendar time t, so theta = -dV/dT, per year
- rho = dV/dr per 1.0 unit of rate

Stencils:
- 1st derivative (f'):
    [f(x - 2h) - 8*f(x - h) + 8*f(x + h) - f(x + 2h)] / (12*h)
- 2nd derivative (f''):
    [-f(x - 2h) + 16*f(x - h) - 30*f(x) + 16*f(x + h) - f(x + 2h)] / (12*h^2)

Bump Defaults (overridable per call):
- DEFAULT_H_SPOT_DELTA_SCALE: 1e-3 (h_S = 1e-3 * S * sigma * sqrt(T))
- DEFAULT_H_SPOT_GAMMA_SCALE: 1e-2 (h_S = 1e-2 * S * sigma * sqrt(T))
- DEFAULT_H_VOLATILITY_SCALE: 1e-3 (h_sigma = 1e-3 * sigma)
- DEFAULT_H_RATE: 1e-4             (h_r = 1e-4)
- DEFAULT_H_TIME_SCALE: 1e-3       (h_T = 1e-3 * T)
"""

from __future__ import annotations

import math
from typing import Literal, TypedDict, overload

from derivrisk.data.validators import (
    validate_dividend_yield,
    validate_option_type,
    validate_rate,
    validate_spot,
    validate_strike,
    validate_time_to_expiry,
    validate_volatility,
)
from derivrisk.models.black_scholes import black_scholes_price

# Named bump defaults (Amendment 3/4)
DEFAULT_H_SPOT_DELTA_SCALE: float = 1e-3
"""Scale factor for spot bump in delta: h_S = 1e-3 * S * sigma * sqrt(T)."""

DEFAULT_H_SPOT_GAMMA_SCALE: float = 1e-2
"""Scale factor for spot bump in gamma: h_S = 1e-2 * S * sigma * sqrt(T)."""

DEFAULT_H_VOLATILITY_SCALE: float = 1e-3
"""Scale factor for volatility bump in vega: h_sigma = 1e-3 * sigma."""

DEFAULT_H_RATE: float = 1e-4
"""Absolute bump size for risk-free rate in rho: h_r = 1e-4."""

DEFAULT_H_TIME_SCALE: float = 1e-3
"""Scale factor for time-to-expiry bump in theta: h_T = 1e-3 * T."""


class FDGreeksResult(TypedDict):
    """Container for finite-difference Greeks and diagnostic pricing stencil values."""

    delta: float
    gamma: float
    vega: float
    theta: float
    rho: float
    max_price_gamma_stencil: float


def _validate_inputs(
    spot: float,
    strike: float,
    time_to_expiry: float,
    rate: float,
    dividend_yield: float,
    volatility: float,
    option_type: str,
) -> None:
    """Validate model inputs before evaluating pricing stencils."""
    validate_spot(spot)
    validate_strike(strike)
    validate_time_to_expiry(time_to_expiry)
    validate_rate(rate)
    validate_dividend_yield(dividend_yield)
    validate_volatility(volatility)
    validate_option_type(option_type)


def fd_delta(
    spot: float,
    strike: float,
    time_to_expiry: float,
    rate: float,
    dividend_yield: float,
    volatility: float,
    option_type: str,
    *,
    h_spot: float | None = None,
) -> float:
    """Compute Delta via 5-point central difference wrt spot S."""
    _validate_inputs(
        spot, strike, time_to_expiry, rate, dividend_yield, volatility, option_type
    )
    if h_spot is None:
        h = DEFAULT_H_SPOT_DELTA_SCALE * spot * volatility * math.sqrt(time_to_expiry)
    else:
        h = h_spot

    if h <= 0:
        raise ValueError(f"Bump size h_spot must be positive, got {h}")
    if spot - 2.0 * h <= 0:
        raise ValueError(
            f"Spot bump violates positivity constraint: "
            f"spot - 2*h = {spot - 2*h} <= 0"
        )

    v_m2 = black_scholes_price(
        spot - 2.0 * h,
        strike,
        time_to_expiry,
        rate,
        dividend_yield,
        volatility,
        option_type,
    )
    v_m1 = black_scholes_price(
        spot - h,
        strike,
        time_to_expiry,
        rate,
        dividend_yield,
        volatility,
        option_type,
    )
    v_p1 = black_scholes_price(
        spot + h,
        strike,
        time_to_expiry,
        rate,
        dividend_yield,
        volatility,
        option_type,
    )
    v_p2 = black_scholes_price(
        spot + 2.0 * h,
        strike,
        time_to_expiry,
        rate,
        dividend_yield,
        volatility,
        option_type,
    )

    return float((v_m2 - 8.0 * v_m1 + 8.0 * v_p1 - v_p2) / (12.0 * h))


@overload
def fd_gamma(
    spot: float,
    strike: float,
    time_to_expiry: float,
    rate: float,
    dividend_yield: float,
    volatility: float,
    option_type: str = "call",
    *,
    h_spot: float | None = None,
    return_max_price: Literal[False] = False,
) -> float: ...


@overload
def fd_gamma(
    spot: float,
    strike: float,
    time_to_expiry: float,
    rate: float,
    dividend_yield: float,
    volatility: float,
    option_type: str = "call",
    *,
    h_spot: float | None = None,
    return_max_price: Literal[True],
) -> tuple[float, float]: ...


def fd_gamma(
    spot: float,
    strike: float,
    time_to_expiry: float,
    rate: float,
    dividend_yield: float,
    volatility: float,
    option_type: str = "call",
    *,
    h_spot: float | None = None,
    return_max_price: bool = False,
) -> float | tuple[float, float]:
    """Compute Gamma via 5-point central difference wrt spot S."""
    _validate_inputs(
        spot, strike, time_to_expiry, rate, dividend_yield, volatility, option_type
    )
    if h_spot is None:
        h = DEFAULT_H_SPOT_GAMMA_SCALE * spot * volatility * math.sqrt(time_to_expiry)
    else:
        h = h_spot

    if h <= 0:
        raise ValueError(f"Bump size h_spot must be positive, got {h}")
    if spot - 2.0 * h <= 0:
        raise ValueError(
            f"Spot bump violates positivity constraint: "
            f"spot - 2*h = {spot - 2*h} <= 0"
        )

    v_m2 = black_scholes_price(
        spot - 2.0 * h,
        strike,
        time_to_expiry,
        rate,
        dividend_yield,
        volatility,
        option_type,
    )
    v_m1 = black_scholes_price(
        spot - h,
        strike,
        time_to_expiry,
        rate,
        dividend_yield,
        volatility,
        option_type,
    )
    v_0 = black_scholes_price(
        spot, strike, time_to_expiry, rate, dividend_yield, volatility, option_type
    )
    v_p1 = black_scholes_price(
        spot + h,
        strike,
        time_to_expiry,
        rate,
        dividend_yield,
        volatility,
        option_type,
    )
    v_p2 = black_scholes_price(
        spot + 2.0 * h,
        strike,
        time_to_expiry,
        rate,
        dividend_yield,
        volatility,
        option_type,
    )

    val = float(
        (-v_m2 + 16.0 * v_m1 - 30.0 * v_0 + 16.0 * v_p1 - v_p2) / (12.0 * h * h)
    )
    if return_max_price:
        max_p = max(abs(v_m2), abs(v_m1), abs(v_0), abs(v_p1), abs(v_p2))
        return val, max_p
    return val


def fd_vega(
    spot: float,
    strike: float,
    time_to_expiry: float,
    rate: float,
    dividend_yield: float,
    volatility: float,
    option_type: str = "call",
    *,
    h_volatility: float | None = None,
) -> float:
    """Compute Vega via 5-point central difference wrt volatility."""
    _validate_inputs(
        spot, strike, time_to_expiry, rate, dividend_yield, volatility, option_type
    )
    if h_volatility is None:
        h = DEFAULT_H_VOLATILITY_SCALE * volatility
    else:
        h = h_volatility

    if h <= 0:
        raise ValueError(f"Bump size h_volatility must be positive, got {h}")
    if volatility - 2.0 * h <= 0:
        raise ValueError(
            f"Volatility bump violates positivity constraint: "
            f"sigma - 2*h = {volatility - 2*h} <= 0"
        )

    v_m2 = black_scholes_price(
        spot,
        strike,
        time_to_expiry,
        rate,
        dividend_yield,
        volatility - 2.0 * h,
        option_type,
    )
    v_m1 = black_scholes_price(
        spot,
        strike,
        time_to_expiry,
        rate,
        dividend_yield,
        volatility - h,
        option_type,
    )
    v_p1 = black_scholes_price(
        spot,
        strike,
        time_to_expiry,
        rate,
        dividend_yield,
        volatility + h,
        option_type,
    )
    v_p2 = black_scholes_price(
        spot,
        strike,
        time_to_expiry,
        rate,
        dividend_yield,
        volatility + 2.0 * h,
        option_type,
    )

    return float((v_m2 - 8.0 * v_m1 + 8.0 * v_p1 - v_p2) / (12.0 * h))


def fd_theta(
    spot: float,
    strike: float,
    time_to_expiry: float,
    rate: float,
    dividend_yield: float,
    volatility: float,
    option_type: str,
    *,
    h_time: float | None = None,
) -> float:
    """Compute Theta = -dV/dT via 5-point central difference wrt time."""
    _validate_inputs(
        spot, strike, time_to_expiry, rate, dividend_yield, volatility, option_type
    )
    if h_time is None:
        h = DEFAULT_H_TIME_SCALE * time_to_expiry
    else:
        h = h_time

    if h <= 0:
        raise ValueError(f"Bump size h_time must be positive, got {h}")
    if time_to_expiry - 2.0 * h <= 0:
        raise ValueError(
            f"Time bump violates positivity constraint: "
            f"T - 2*h = {time_to_expiry - 2*h} <= 0"
        )

    v_m2 = black_scholes_price(
        spot,
        strike,
        time_to_expiry - 2.0 * h,
        rate,
        dividend_yield,
        volatility,
        option_type,
    )
    v_m1 = black_scholes_price(
        spot,
        strike,
        time_to_expiry - h,
        rate,
        dividend_yield,
        volatility,
        option_type,
    )
    v_p1 = black_scholes_price(
        spot,
        strike,
        time_to_expiry + h,
        rate,
        dividend_yield,
        volatility,
        option_type,
    )
    v_p2 = black_scholes_price(
        spot,
        strike,
        time_to_expiry + 2.0 * h,
        rate,
        dividend_yield,
        volatility,
        option_type,
    )

    return float(-(v_m2 - 8.0 * v_m1 + 8.0 * v_p1 - v_p2) / (12.0 * h))


def fd_rho(
    spot: float,
    strike: float,
    time_to_expiry: float,
    rate: float,
    dividend_yield: float,
    volatility: float,
    option_type: str,
    *,
    h_rate: float | None = None,
) -> float:
    """Compute Rho via 5-point central difference wrt interest rate r."""
    _validate_inputs(
        spot, strike, time_to_expiry, rate, dividend_yield, volatility, option_type
    )
    if h_rate is None:
        h = DEFAULT_H_RATE
    else:
        h = h_rate

    if h <= 0:
        raise ValueError(f"Bump size h_rate must be positive, got {h}")

    v_m2 = black_scholes_price(
        spot,
        strike,
        time_to_expiry,
        rate - 2.0 * h,
        dividend_yield,
        volatility,
        option_type,
    )
    v_m1 = black_scholes_price(
        spot,
        strike,
        time_to_expiry,
        rate - h,
        dividend_yield,
        volatility,
        option_type,
    )
    v_p1 = black_scholes_price(
        spot,
        strike,
        time_to_expiry,
        rate + h,
        dividend_yield,
        volatility,
        option_type,
    )
    v_p2 = black_scholes_price(
        spot,
        strike,
        time_to_expiry,
        rate + 2.0 * h,
        dividend_yield,
        volatility,
        option_type,
    )

    return float((v_m2 - 8.0 * v_m1 + 8.0 * v_p1 - v_p2) / (12.0 * h))


def fd_greeks(
    spot: float,
    strike: float,
    time_to_expiry: float,
    rate: float,
    dividend_yield: float,
    volatility: float,
    option_type: str,
    *,
    h_spot_delta: float | None = None,
    h_spot_gamma: float | None = None,
    h_volatility: float | None = None,
    h_time: float | None = None,
    h_rate: float | None = None,
) -> FDGreeksResult:
    """Compute all five finite-difference Greeks with 5-point stencils."""
    g_res, max_p = fd_gamma(
        spot,
        strike,
        time_to_expiry,
        rate,
        dividend_yield,
        volatility,
        option_type,
        h_spot=h_spot_gamma,
        return_max_price=True,
    )

    return FDGreeksResult(
        delta=fd_delta(
            spot,
            strike,
            time_to_expiry,
            rate,
            dividend_yield,
            volatility,
            option_type,
            h_spot=h_spot_delta,
        ),
        gamma=g_res,
        vega=fd_vega(
            spot,
            strike,
            time_to_expiry,
            rate,
            dividend_yield,
            volatility,
            option_type,
            h_volatility=h_volatility,
        ),
        theta=fd_theta(
            spot,
            strike,
            time_to_expiry,
            rate,
            dividend_yield,
            volatility,
            option_type,
            h_time=h_time,
        ),
        rho=fd_rho(
            spot,
            strike,
            time_to_expiry,
            rate,
            dividend_yield,
            volatility,
            option_type,
            h_rate=h_rate,
        ),
        max_price_gamma_stencil=max_p,
    )
