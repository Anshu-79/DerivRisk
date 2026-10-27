"""Unit tests for Black-Scholes pricing core.

Tests:
- Put-call parity across 648 combinations (Test B)
- Price bounds across 648 combinations (Test C)
- Zero-volatility limit for sigma in {1e-8, 1e-10} (Test D)
- Determinism and purity (Test F)
- NumPy broadcasting vectorization correctness
"""

import itertools
import math

import numpy as np
import pytest

from derivrisk.models.black_scholes import black_scholes_price

# Grid definition from specification:
# S in {50, 100, 150} (3)
# K in {40, 100, 180} (3)
# T in {1/52, 0.25, 1, 5} (4)
# sigma in {0.05, 0.2, 0.8} (3)
# r in {-0.005, 0.0, 0.03} (3)
# q in {0.0, 0.02} (2)
# Total combinations: 3 * 3 * 4 * 3 * 3 * 2 = 648
GRID_S = [50.0, 100.0, 150.0]
GRID_K = [40.0, 100.0, 180.0]
GRID_T = [1.0 / 52.0, 0.25, 1.0, 5.0]
GRID_SIGMA = [0.05, 0.2, 0.8]
GRID_R = [-0.005, 0.0, 0.03]
GRID_Q = [0.0, 0.02]

PARITY_GRID = list(
    itertools.product(GRID_S, GRID_K, GRID_T, GRID_SIGMA, GRID_R, GRID_Q)
)


def test_grid_size() -> None:
    assert len(PARITY_GRID) == 648


@pytest.mark.parametrize("S, K, T, sigma, r, q", PARITY_GRID)
def test_put_call_parity(
    S: float, K: float, T: float, sigma: float, r: float, q: float
) -> None:
    """Test B: Put-call parity |C - P - (S exp(-qT) - K exp(-rT))| <= 1e-10."""
    call = black_scholes_price(
        spot=S,
        strike=K,
        time_to_expiry=T,
        rate=r,
        dividend_yield=q,
        volatility=sigma,
        option_type="call",
    )
    put = black_scholes_price(
        spot=S,
        strike=K,
        time_to_expiry=T,
        rate=r,
        dividend_yield=q,
        volatility=sigma,
        option_type="put",
    )

    forward_discounted = S * math.exp(-q * T) - K * math.exp(-r * T)
    residual = abs(call - put - forward_discounted)
    assert residual <= 1e-10, (
        f"Put-call parity violated: residual={residual} > 1e-10 for "
        f"S={S}, K={K}, T={T}, sigma={sigma}, r={r}, q={q}"
    )


@pytest.mark.parametrize("S, K, T, sigma, r, q", PARITY_GRID)
def test_price_bounds(
    S: float, K: float, T: float, sigma: float, r: float, q: float
) -> None:
    """Test C: No-arbitrage price bounds with 1e-12 tolerance for float rounding.

    - max(S exp(-qT) - K exp(-rT), 0) <= C <= S exp(-qT)
    - max(K exp(-rT) - S exp(-qT), 0) <= P <= K exp(-rT)
    """
    tol = 1e-12
    call = black_scholes_price(
        spot=S,
        strike=K,
        time_to_expiry=T,
        rate=r,
        dividend_yield=q,
        volatility=sigma,
        option_type="call",
    )
    put = black_scholes_price(
        spot=S,
        strike=K,
        time_to_expiry=T,
        rate=r,
        dividend_yield=q,
        volatility=sigma,
        option_type="put",
    )

    s_discounted = S * math.exp(-q * T)
    k_discounted = K * math.exp(-r * T)

    call_lower_bound = max(s_discounted - k_discounted, 0.0)
    call_upper_bound = s_discounted

    put_lower_bound = max(k_discounted - s_discounted, 0.0)
    put_upper_bound = k_discounted

    assert call >= call_lower_bound - tol, (
        f"Call below lower bound: {call} < {call_lower_bound} for "
        f"S={S}, K={K}, T={T}, sigma={sigma}, r={r}, q={q}"
    )
    assert call <= call_upper_bound + tol, (
        f"Call above upper bound: {call} > {call_upper_bound} for "
        f"S={S}, K={K}, T={T}, sigma={sigma}, r={r}, q={q}"
    )

    assert put >= put_lower_bound - tol, (
        f"Put below lower bound: {put} < {put_lower_bound} for "
        f"S={S}, K={K}, T={T}, sigma={sigma}, r={r}, q={q}"
    )
    assert put <= put_upper_bound + tol, (
        f"Put above upper bound: {put} > {put_upper_bound} for "
        f"S={S}, K={K}, T={T}, sigma={sigma}, r={r}, q={q}"
    )


ZERO_VOL_GRID = list(
    itertools.product(GRID_S, GRID_K, GRID_T, [1e-8, 1e-10], GRID_R, GRID_Q)
)


@pytest.mark.parametrize("S, K, T, sigma, r, q", ZERO_VOL_GRID)
def test_zero_volatility_limit(
    S: float, K: float, T: float, sigma: float, r: float, q: float
) -> None:
    """Test D: Zero-volatility limit for sigma in {1e-8, 1e-10}.

    Assert call price is within 1e-8 of max(S exp(-qT) - K exp(-rT), 0)
    and put price is within 1e-8 of max(K exp(-rT) - S exp(-qT), 0).
    """
    call = black_scholes_price(
        spot=S,
        strike=K,
        time_to_expiry=T,
        rate=r,
        dividend_yield=q,
        volatility=sigma,
        option_type="call",
    )
    put = black_scholes_price(
        spot=S,
        strike=K,
        time_to_expiry=T,
        rate=r,
        dividend_yield=q,
        volatility=sigma,
        option_type="put",
    )

    s_discounted = S * math.exp(-q * T)
    k_discounted = K * math.exp(-r * T)
    intrinsic_call = max(s_discounted - k_discounted, 0.0)
    intrinsic_put = max(k_discounted - s_discounted, 0.0)

    assert abs(call - intrinsic_call) <= 1e-8, (
        f"Call zero-vol limit failed: diff={abs(call - intrinsic_call)} > 1e-8 for "
        f"S={S}, K={K}, T={T}, sigma={sigma}, r={r}, q={q}"
    )
    assert abs(put - intrinsic_put) <= 1e-8, (
        f"Put zero-vol limit failed: diff={abs(put - intrinsic_put)} > 1e-8 for "
        f"S={S}, K={K}, T={T}, sigma={sigma}, r={r}, q={q}"
    )


def test_determinism_and_purity() -> None:
    """Test F: Pricer determinism and input purity."""
    s = 100.0
    k_arr = np.array([80.0, 100.0, 120.0])
    k_copy = k_arr.copy()
    t = 1.0
    r = 0.03
    q = 0.01
    vol = 0.25

    # First call
    price1 = black_scholes_price(s, k_arr, t, r, q, vol, "call")
    # Second call with identical inputs
    price2 = black_scholes_price(s, k_arr, t, r, q, vol, "call")

    # Bit-identical results
    np.testing.assert_array_equal(price1, price2)

    # Input arrays must not be mutated
    np.testing.assert_array_equal(k_arr, k_copy)


def test_vectorization_against_scalar_calls() -> None:
    """Verify that vectorized pricing matches element-by-element scalar pricing."""
    strikes = np.array([50.0, 80.0, 100.0, 120.0, 150.0])
    maturities = np.array([0.1, 0.5, 1.0, 2.0, 5.0])
    s = 100.0
    r = 0.02
    q = 0.01
    vol = 0.2

    # Broadcast strikes (column) and maturities (row)
    k_grid, t_grid = np.meshgrid(strikes, maturities)

    vec_calls = black_scholes_price(s, k_grid, t_grid, r, q, vol, "call")
    vec_puts = black_scholes_price(s, k_grid, t_grid, r, q, vol, "put")

    for i in range(len(maturities)):
        for j in range(len(strikes)):
            k_val = float(strikes[j])
            t_val = float(maturities[i])
            scalar_call = black_scholes_price(s, k_val, t_val, r, q, vol, "call")
            scalar_put = black_scholes_price(s, k_val, t_val, r, q, vol, "put")
            assert math.isclose(
                vec_calls[i, j], scalar_call, rel_tol=1e-14, abs_tol=1e-14
            )
            assert math.isclose(
                vec_puts[i, j], scalar_put, rel_tol=1e-14, abs_tol=1e-14
            )
