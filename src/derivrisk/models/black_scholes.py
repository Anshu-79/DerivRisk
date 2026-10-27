"""Black-Scholes analytical pricing model for European options.

Implements the classic Black-Scholes (1973) and Merton (1973) continuous-dividend
option pricing formulas with vectorization support across strikes and maturities.
"""

from __future__ import annotations

from typing import overload

import numpy as np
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

# Threshold for total volatility sigma * sqrt(T) below which the zero-volatility
# intrinsic limit is applied to prevent numerical divergence or floating-point overflow.
_ZERO_VOL_TOLERANCE: float = 1e-7


@overload
def black_scholes_price(
    spot: float,
    strike: float,
    time_to_expiry: float,
    rate: float,
    dividend_yield: float,
    volatility: float,
    option_type: str,
) -> float: ...


@overload
def black_scholes_price(
    spot: float | np.ndarray,
    strike: float | np.ndarray,
    time_to_expiry: float | np.ndarray,
    rate: float | np.ndarray,
    dividend_yield: float | np.ndarray,
    volatility: float | np.ndarray,
    option_type: str,
) -> float | np.ndarray: ...


def black_scholes_price(
    spot: float | np.ndarray,
    strike: float | np.ndarray,
    time_to_expiry: float | np.ndarray,
    rate: float | np.ndarray,
    dividend_yield: float | np.ndarray,
    volatility: float | np.ndarray,
    option_type: str,
) -> float | np.ndarray:
    r"""Compute the Black-Scholes European option price with continuous dividend yield.

    Mathematical Formulation:
        The pricing equations follow the Black-Scholes-Merton model with continuous
        dividend yield:

        .. math::
            d_1 = \frac{\ln(S / K) + (r - q + \frac{1}{2}\sigma^2) T}{\sigma \sqrt{T}}
            d_2 = d_1 - \sigma \sqrt{T}

            C = S e^{-q T} N(d_1) - K e^{-r T} N(d_2)
            P = K e^{-r T} N(-d_2) - S e^{-q T} N(-d_1)

        where:
            - :math:`S` is the underlying asset spot price.
            - :math:`K` is the strike price.
            - :math:`T` is the time to expiry in years.
            - :math:`r` is the continuously compounded risk-free rate.
            - :math:`q` is the continuous dividend yield.
            - :math:`\sigma` is the annualized asset volatility.
            - :math:`N(\cdot)` is the standard normal cumulative distribution function.

    Model Assumptions:
        1. Geometric Brownian Motion: Underlying spot price follows
           :math:`dS_t = (r - q) S_t dt + \sigma S_t dW_t` under the
           risk-neutral measure.
        2. Constant Parameters: Volatility :math:`\sigma`, risk-free rate :math:`r`,
           and dividend yield :math:`q` remain constant over the life of the option.
        3. Frictionless Markets: No transaction costs, bid-ask spreads, or taxes;
           unrestricted continuous trading and short selling.
        4. European Exercise: The option can only be exercised at expiry :math:`T`.

    Known Limitations:
        1. Volatility Smile/Skew: Cannot capture market-implied volatility smiles or
           skews across strikes and tenors (assumes lognormal asset distribution).
        2. Fat Tails and Jumps: Fails to model discontinuous price jumps, extreme
           drawdowns, or heavy-tailed empirical asset return distributions.
        3. Interest Rate and Dividend Dynamics: Ignores stochastic interest rates,
           term structure shape, and discrete dividend payments.
        4. Early Exercise: Does not account for early exercise optionality present in
           American-style contracts.
        5. Zero-Volatility Asymptote: At :math:`\sigma \to 0`, standard division by
           :math:`\sigma\sqrt{T}` is singular; handled via the analytical
           intrinsic limit.

    Args:
        spot: Underlying asset spot price S (> 0).
        strike: Option strike price K (> 0). Scalar or NumPy array.
        time_to_expiry: Time to expiration T in years (> 0). Scalar or NumPy array.
        rate: Risk-free rate r (finite). Scalar or NumPy array.
        dividend_yield: Continuous dividend yield q (finite). Scalar or NumPy array.
        volatility: Annualized volatility sigma (0 < sigma <= 5.0). Scalar or array.
        option_type: Exactly 'call' or 'put' (case-sensitive).

    Returns:
        The European option price as a float (if all inputs are scalar) or a NumPy
        array matching the broadcasted shape of the inputs.

    Raises:
        ValueError: If any input fails domain validation checks (FR-4).
    """
    validate_option_type(option_type)

    is_scalar = (
        isinstance(spot, (int, float))
        and isinstance(strike, (int, float))
        and isinstance(time_to_expiry, (int, float))
        and isinstance(rate, (int, float))
        and isinstance(dividend_yield, (int, float))
        and isinstance(volatility, (int, float))
    )

    s = np.asarray(spot, dtype=np.float64)
    k = np.asarray(strike, dtype=np.float64)
    t = np.asarray(time_to_expiry, dtype=np.float64)
    r = np.asarray(rate, dtype=np.float64)
    q = np.asarray(dividend_yield, dtype=np.float64)
    vol = np.asarray(volatility, dtype=np.float64)

    validate_spot(s)
    validate_strike(k)
    validate_time_to_expiry(t)
    validate_rate(r)
    validate_dividend_yield(q)
    validate_volatility(vol)

    df_q = np.exp(-q * t)
    df_r = np.exp(-r * t)
    sig_sqrt_t = vol * np.sqrt(t)

    # Detect near-zero volatility where standard Black-Scholes formula diverges
    is_zero_vol = sig_sqrt_t <= _ZERO_VOL_TOLERANCE
    safe_sig_sqrt_t = np.where(is_zero_vol, 1.0, sig_sqrt_t)

    d1 = (np.log(s / k) + (r - q + 0.5 * vol**2) * t) / safe_sig_sqrt_t
    d2 = d1 - safe_sig_sqrt_t

    # Cast scipy norm.cdf output to float64 ndarray to maintain strict typing
    cdf_d1: np.ndarray = np.asarray(norm.cdf(d1), dtype=np.float64)
    cdf_d2: np.ndarray = np.asarray(norm.cdf(d2), dtype=np.float64)
    cdf_neg_d1: np.ndarray = np.asarray(norm.cdf(-d1), dtype=np.float64)
    cdf_neg_d2: np.ndarray = np.asarray(norm.cdf(-d2), dtype=np.float64)

    if option_type == "call":
        formula_price = s * df_q * cdf_d1 - k * df_r * cdf_d2
        intrinsic = np.maximum(s * df_q - k * df_r, 0.0)
    else:
        formula_price = k * df_r * cdf_neg_d2 - s * df_q * cdf_neg_d1
        intrinsic = np.maximum(k * df_r - s * df_q, 0.0)

    price: np.ndarray = np.where(is_zero_vol, intrinsic, formula_price)

    if is_scalar:
        return float(price.item())
    return price
