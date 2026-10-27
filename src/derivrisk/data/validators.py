"""Input validation functions for derivatives pricing and risk analytics.

Enforces domain boundaries (FR-4) for financial model inputs, ensuring
numerical stability and preventing non-finite or out-of-bounds parameters.
"""

from __future__ import annotations

import math
from typing import Final

import numpy as np

MAX_VOLATILITY: Final[float] = 5.0


def _find_first_invalid_scalar(
    arr: np.ndarray,
    min_val: float | None = None,
    max_val: float | None = None,
    strict_min: bool = True,
    strict_max: bool = False,
) -> float | None:
    """Helper to detect non-finite or out-of-range elements in a NumPy array.

    Returns the first offending value encountered, or None if all are valid.
    """
    flat = arr.ravel()
    non_finite_mask = ~np.isfinite(flat)
    if np.any(non_finite_mask):
        return float(flat[non_finite_mask][0])

    if min_val is not None:
        min_mask = flat <= min_val if strict_min else flat < min_val
        if np.any(min_mask):
            return float(flat[min_mask][0])

    if max_val is not None:
        max_mask = flat >= max_val if strict_max else flat > max_val
        if np.any(max_mask):
            return float(flat[max_mask][0])

    return None


def validate_spot(spot: float | np.ndarray) -> None:
    """Validate spot price S.

    Args:
        spot: Underlying spot price (scalar or array).

    Raises:
        ValueError: If spot is not finite or not strictly positive (> 0).
    """
    if isinstance(spot, np.ndarray):
        invalid_val = _find_first_invalid_scalar(spot, min_val=0.0, strict_min=True)
        if invalid_val is not None:
            raise ValueError(
                f"Invalid spot: {invalid_val}. Spot must be finite and > 0."
            )
        return

    if not isinstance(spot, (int, float)) or not math.isfinite(spot) or spot <= 0.0:
        raise ValueError(f"Invalid spot: {spot}. Spot must be finite and > 0.")


def validate_strike(strike: float | np.ndarray) -> None:
    """Validate option strike K.

    Args:
        strike: Option strike price (scalar or array).

    Raises:
        ValueError: If strike is not finite or not strictly positive (> 0).
    """
    if isinstance(strike, np.ndarray):
        invalid_val = _find_first_invalid_scalar(strike, min_val=0.0, strict_min=True)
        if invalid_val is not None:
            raise ValueError(
                f"Invalid strike: {invalid_val}. Strike must be finite and > 0."
            )
        return

    is_numeric = isinstance(strike, (int, float))
    if not is_numeric or not math.isfinite(strike) or strike <= 0.0:
        raise ValueError(f"Invalid strike: {strike}. Strike must be finite and > 0.")


def validate_time_to_expiry(time_to_expiry: float | np.ndarray) -> None:
    """Validate time to expiry T in years.

    Args:
        time_to_expiry: Time to expiry in years (scalar or array).

    Raises:
        ValueError: If time to expiry is not finite or not strictly positive (> 0).
    """
    if isinstance(time_to_expiry, np.ndarray):
        invalid_val = _find_first_invalid_scalar(
            time_to_expiry, min_val=0.0, strict_min=True
        )
        if invalid_val is not None:
            raise ValueError(
                f"Invalid time to expiry: {invalid_val}. "
                f"Time to expiry must be finite and > 0."
            )
        return

    if (
        not isinstance(time_to_expiry, (int, float))
        or not math.isfinite(time_to_expiry)
        or time_to_expiry <= 0.0
    ):
        raise ValueError(
            f"Invalid time to expiry: {time_to_expiry}. "
            f"Time to expiry must be finite and > 0."
        )


def validate_volatility(volatility: float | np.ndarray) -> None:
    """Validate annualized volatility sigma.

    Args:
        volatility: Volatility sigma (scalar or array).

    Raises:
        ValueError: If volatility is not finite or outside 0 < sigma <= MAX_VOLATILITY.
    """
    if isinstance(volatility, np.ndarray):
        invalid_val = _find_first_invalid_scalar(
            volatility,
            min_val=0.0,
            max_val=MAX_VOLATILITY,
            strict_min=True,
            strict_max=False,
        )
        if invalid_val is not None:
            raise ValueError(
                f"Invalid volatility: {invalid_val}. "
                f"Volatility must be finite and satisfy 0 < sigma <= {MAX_VOLATILITY}."
            )
        return

    if (
        not isinstance(volatility, (int, float))
        or not math.isfinite(volatility)
        or volatility <= 0.0
        or volatility > MAX_VOLATILITY
    ):
        raise ValueError(
            f"Invalid volatility: {volatility}. "
            f"Volatility must be finite and satisfy 0 < sigma <= {MAX_VOLATILITY}."
        )


def validate_rate(rate: float | np.ndarray) -> None:
    """Validate risk-free interest rate r.

    Negative interest rates are permissible, but values must be finite.

    Args:
        rate: Risk-free rate (scalar or array).

    Raises:
        ValueError: If rate is not finite.
    """
    if isinstance(rate, np.ndarray):
        invalid_val = _find_first_invalid_scalar(rate)
        if invalid_val is not None:
            raise ValueError(f"Invalid rate: {invalid_val}. Rate must be finite.")
        return

    if not isinstance(rate, (int, float)) or not math.isfinite(rate):
        raise ValueError(f"Invalid rate: {rate}. Rate must be finite.")


def validate_dividend_yield(dividend_yield: float | np.ndarray) -> None:
    """Validate continuous dividend yield q.

    Negative dividend yields (e.g. borrow cost or foreign interest differentials)
    are permissible, but values must be finite.

    Args:
        dividend_yield: Continuous dividend yield (scalar or array).

    Raises:
        ValueError: If dividend yield is not finite.
    """
    if isinstance(dividend_yield, np.ndarray):
        invalid_val = _find_first_invalid_scalar(dividend_yield)
        if invalid_val is not None:
            raise ValueError(
                f"Invalid dividend yield: {invalid_val}. "
                f"Dividend yield must be finite."
            )
        return

    is_num = isinstance(dividend_yield, (int, float))
    if not is_num or not math.isfinite(dividend_yield):
        raise ValueError(
            f"Invalid dividend yield: {dividend_yield}. Dividend yield must be finite."
        )


def validate_option_type(option_type: str) -> None:
    """Validate option type string.

    Must be exactly 'call' or 'put' (case-sensitive).

    Args:
        option_type: Option type string.

    Raises:
        ValueError: If option_type is not 'call' or 'put'.
    """
    if option_type not in ("call", "put"):
        raise ValueError(
            f"Invalid option type: '{option_type}'. "
            f"Option type must be exactly 'call' or 'put'."
        )
