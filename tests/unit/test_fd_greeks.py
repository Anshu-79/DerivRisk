"""Unit tests for finite-difference Greeks across 648 grid points (Test B).

Asserts every FD Greek is within tolerance of analytical Black-Scholes Greeks.
Zero failures required across all 648 points (1,296 option cases).
"""

import itertools
import math

import pytest

from derivrisk.risk.fd_greeks import (
    DEFAULT_H_SPOT_GAMMA_SCALE,
    fd_delta,
    fd_gamma,
    fd_rho,
    fd_theta,
    fd_vega,
)
from derivrisk.risk.greeks import (
    black_scholes_delta,
    black_scholes_gamma,
    black_scholes_rho,
    black_scholes_theta,
    black_scholes_vega,
)
from derivrisk.risk.reconciliation import (
    ABS_FLOOR_DELTA,
    ABS_FLOOR_RHO,
    ABS_FLOOR_THETA,
    ABS_FLOOR_VEGA,
    REL_TOL_DELTA,
    REL_TOL_GAMMA,
    REL_TOL_RHO,
    REL_TOL_THETA,
    REL_TOL_VEGA,
    calculate_gamma_abs_floor,
    check_greek_tolerance,
)

GRID_S = [50.0, 100.0, 150.0]
GRID_K = [40.0, 100.0, 180.0]
GRID_T = [1.0 / 52.0, 0.25, 1.0, 5.0]
GRID_SIGMA = [0.05, 0.2, 0.8]
GRID_R = [-0.005, 0.0, 0.03]
GRID_Q = [0.0, 0.02]

GRID_POINTS = list(
    itertools.product(GRID_S, GRID_K, GRID_T, GRID_SIGMA, GRID_R, GRID_Q)
)


def test_grid_size() -> None:
    assert len(GRID_POINTS) == 648


@pytest.mark.parametrize("S, K, T, sigma, r, q", GRID_POINTS)
@pytest.mark.parametrize("opt_type", ["call", "put"])
def test_fd_greeks_within_tolerance(
    S: float,
    K: float,
    T: float,
    sigma: float,
    r: float,
    q: float,
    opt_type: str,
) -> None:
    """Assert all 5 FD Greeks match analytical Greeks within tolerance."""
    # 1. Delta
    a_delta = black_scholes_delta(S, K, T, r, q, sigma, opt_type)
    f_delta = fd_delta(S, K, T, r, q, sigma, opt_type)
    _, _, _, flagged_delta = check_greek_tolerance(
        a_delta, f_delta, REL_TOL_DELTA, ABS_FLOOR_DELTA
    )
    assert not flagged_delta, (
        f"Delta FD failure: a={a_delta}, fd={f_delta} "
        f"at S={S}, K={K}, T={T}, sigma={sigma}, r={r}, q={q}, type={opt_type}"
    )

    # 2. Gamma
    a_gamma = black_scholes_gamma(S, K, T, r, q, sigma, opt_type)
    f_gamma, max_p = fd_gamma(S, K, T, r, q, sigma, opt_type, return_max_price=True)
    h_S_gamma = DEFAULT_H_SPOT_GAMMA_SCALE * S * sigma * math.sqrt(T)
    gamma_floor = calculate_gamma_abs_floor(max_p, h_S_gamma)
    _, _, _, flagged_gamma = check_greek_tolerance(
        a_gamma, f_gamma, REL_TOL_GAMMA, gamma_floor
    )
    assert not flagged_gamma, (
        f"Gamma FD failure: a={a_gamma}, fd={f_gamma}, floor={gamma_floor} "
        f"at S={S}, K={K}, T={T}, sigma={sigma}, r={r}, q={q}, type={opt_type}"
    )

    # 3. Vega
    a_vega = black_scholes_vega(S, K, T, r, q, sigma, opt_type)
    f_vega = fd_vega(S, K, T, r, q, sigma, opt_type)
    _, _, _, flagged_vega = check_greek_tolerance(
        a_vega, f_vega, REL_TOL_VEGA, ABS_FLOOR_VEGA
    )
    assert not flagged_vega, (
        f"Vega FD failure: a={a_vega}, fd={f_vega} "
        f"at S={S}, K={K}, T={T}, sigma={sigma}, r={r}, q={q}, type={opt_type}"
    )

    # 4. Theta
    a_theta = black_scholes_theta(S, K, T, r, q, sigma, opt_type)
    f_theta = fd_theta(S, K, T, r, q, sigma, opt_type)
    _, _, _, flagged_theta = check_greek_tolerance(
        a_theta, f_theta, REL_TOL_THETA, ABS_FLOOR_THETA
    )
    assert not flagged_theta, (
        f"Theta FD failure: a={a_theta}, fd={f_theta} "
        f"at S={S}, K={K}, T={T}, sigma={sigma}, r={r}, q={q}, type={opt_type}"
    )

    # 5. Rho
    a_rho = black_scholes_rho(S, K, T, r, q, sigma, opt_type)
    f_rho = fd_rho(S, K, T, r, q, sigma, opt_type)
    _, _, _, flagged_rho = check_greek_tolerance(
        a_rho, f_rho, REL_TOL_RHO, ABS_FLOOR_RHO
    )
    assert not flagged_rho, (
        f"Rho FD failure: a={a_rho}, fd={f_rho} "
        f"at S={S}, K={K}, T={T}, sigma={sigma}, r={r}, q={q}, type={opt_type}"
    )


def test_constraint_violations() -> None:
    """Ensure ValueError is raised if bumps violate domain positivity constraints."""
    # Negative time bump
    with pytest.raises(ValueError, match="violates positivity constraint"):
        fd_theta(
            100.0, 100.0, 1e-4, 0.05, 0.0, 0.2, "call", h_time=1e-4
        )  # T - 2h = -1e-4 <= 0

    # Negative volatility bump
    with pytest.raises(ValueError, match="violates positivity constraint"):
        fd_vega(
            100.0, 100.0, 1.0, 0.05, 0.0, 1e-4, "call", h_volatility=1e-4
        )  # sigma - 2h <= 0

    # Negative spot bump
    with pytest.raises(ValueError, match="violates positivity constraint"):
        fd_delta(1.0, 100.0, 1.0, 0.05, 0.0, 0.2, "call", h_spot=1.0)

    with pytest.raises(ValueError, match="violates positivity constraint"):
        fd_gamma(1.0, 100.0, 1.0, 0.05, 0.0, 0.2, "call", h_spot=1.0)

    # Non-positive bump sizes
    with pytest.raises(ValueError, match="must be positive"):
        fd_delta(100.0, 100.0, 1.0, 0.05, 0.0, 0.2, "call", h_spot=0.0)

    with pytest.raises(ValueError, match="must be positive"):
        fd_gamma(100.0, 100.0, 1.0, 0.05, 0.0, 0.2, "call", h_spot=-0.01)

    with pytest.raises(ValueError, match="must be positive"):
        fd_vega(100.0, 100.0, 1.0, 0.05, 0.0, 0.2, "call", h_volatility=0.0)

    with pytest.raises(ValueError, match="must be positive"):
        fd_theta(100.0, 100.0, 1.0, 0.05, 0.0, 0.2, "call", h_time=-0.1)

    with pytest.raises(ValueError, match="must be positive"):
        fd_rho(100.0, 100.0, 1.0, 0.05, 0.0, 0.2, "call", h_rate=0.0)
