"""Reconciliation module comparing analytical and finite-difference Greeks.

Tolerances and checks:
- Delta: REL_TOL = 1e-6, ABS_FLOOR = 1e-8.
  (1e-6 relative tracks 1st derivative closely).
- Gamma: REL_TOL = 1e-4, ABS_FLOOR = max(1e-8, 10 * eps * max|V| / h_S^2).
  (1e-4 relative bounds curvature; floor combines original 1e-8 and roundoff).
- Vega:  REL_TOL = 1e-6, ABS_FLOOR = 1e-8.
  (1e-6 relative tracks volatility sensitivity).
- Theta: REL_TOL = 1e-4, ABS_FLOOR = 1e-6.
  (1e-4 relative tracks time decay; floor handles small calendar theta).
- Rho:   REL_TOL = 1e-6, ABS_FLOOR = 1e-8.
  (1e-6 relative tracks interest rate sensitivity).

Criterion: |fd - analytic| <= max(ABS_FLOOR, REL_TOL * |analytic|)
"""

from __future__ import annotations

from typing import TypedDict

import numpy as np

# Tolerances (Amendment 3/4)
REL_TOL_DELTA: float = 1e-6
"""Relative tolerance for Delta: 1e-6 relative tracks 1st derivative."""

ABS_FLOOR_DELTA: float = 1e-8
"""Absolute floor for Delta: 1e-8 handles deep OTM vanishing values."""

REL_TOL_GAMMA: float = 1e-4
"""Relative tolerance for Gamma: 1e-4 tracks 2nd derivative curvature."""

ABS_FLOOR_GAMMA_BASE: float = 1e-8
"""Baseline absolute floor for Gamma: approved original specification floor."""

REL_TOL_VEGA: float = 1e-6
"""Relative tolerance for Vega: 1e-6 tracks smooth volatility sensitivity."""

ABS_FLOOR_VEGA: float = 1e-8
"""Absolute floor for Vega: 1e-8 handles vanishing tail sensitivities."""

REL_TOL_THETA: float = 1e-4
"""Relative tolerance for Theta: 1e-4 accommodates non-linear time decay."""

ABS_FLOOR_THETA: float = 1e-6
"""Absolute floor for Theta: 1e-6 handles small calendar time decay."""

REL_TOL_RHO: float = 1e-6
"""Relative tolerance for Rho: 1e-6 tracks linear interest rate sensitivity."""

ABS_FLOOR_RHO: float = 1e-8
"""Absolute floor for Rho: 1e-8 handles near-zero rate sensitivities."""

_EPS: float = float(np.finfo(float).eps)


class GreekComparison(TypedDict):
    """Comparison results for a single Greek."""

    analytic: float
    fd: float
    abs_diff: float
    rel_diff: float
    tolerance: float
    flagged: bool


class ReconciliationReport(TypedDict):
    """Full reconciliation report for all five primary option Greeks."""

    delta: GreekComparison
    gamma: GreekComparison
    vega: GreekComparison
    theta: GreekComparison
    rho: GreekComparison
    all_passed: bool


def calculate_gamma_abs_floor(max_price: float, h_spot: float) -> float:
    """Calculate Gamma absolute floor according to Amendment 4:

    ABS_FLOOR_gamma = max(1e-8, 10 * eps * max|V| / h_S^2)
    where 1e-8 is the approved original floor and the roundoff term
    bounds stencil cancellation.
    """
    if h_spot <= 0:
        raise ValueError(f"Spot step h_spot must be positive, got {h_spot}")
    roundoff_term = 10.0 * _EPS * max_price / (h_spot * h_spot)
    return max(ABS_FLOOR_GAMMA_BASE, roundoff_term)


def check_greek_tolerance(
    analytic: float,
    fd: float,
    rel_tol: float,
    abs_floor: float,
) -> tuple[float, float, float, bool]:
    """Check whether a finite-difference Greek agrees within tolerance.

    Returns:
        (abs_diff, rel_diff, tolerance, flagged)
    """
    abs_diff = abs(fd - analytic)
    abs_analytic = abs(analytic)
    tol = max(abs_floor, rel_tol * abs_analytic)

    if abs_analytic > 0.0:
        rel_diff = abs_diff / abs_analytic
    else:
        rel_diff = 0.0 if abs_diff == 0.0 else float("inf")

    flagged = abs_diff > tol
    return abs_diff, rel_diff, tol, flagged


def reconcile_greeks(
    analytic_greeks: dict[str, float],
    fd_greeks: dict[str, float],
    *,
    h_spot_gamma: float,
    max_price_gamma: float = 0.0,
    rel_tol_delta: float = REL_TOL_DELTA,
    abs_floor_delta: float = ABS_FLOOR_DELTA,
    rel_tol_gamma: float = REL_TOL_GAMMA,
    rel_tol_vega: float = REL_TOL_VEGA,
    abs_floor_vega: float = ABS_FLOOR_VEGA,
    rel_tol_theta: float = REL_TOL_THETA,
    abs_floor_theta: float = ABS_FLOOR_THETA,
    rel_tol_rho: float = REL_TOL_RHO,
    abs_floor_rho: float = ABS_FLOOR_RHO,
) -> ReconciliationReport:
    """Reconcile analytical and finite-difference Greeks and report diffs."""
    gamma_floor = calculate_gamma_abs_floor(max_price_gamma, h_spot_gamma)

    configs = {
        "delta": (rel_tol_delta, abs_floor_delta),
        "gamma": (rel_tol_gamma, gamma_floor),
        "vega": (rel_tol_vega, abs_floor_vega),
        "theta": (rel_tol_theta, abs_floor_theta),
        "rho": (rel_tol_rho, abs_floor_rho),
    }

    report: dict[str, GreekComparison] = {}
    all_passed = True

    for greek, (r_tol, a_floor) in configs.items():
        a_val = analytic_greeks[greek]
        f_val = fd_greeks[greek]
        abs_d, rel_d, tol, flagged = check_greek_tolerance(a_val, f_val, r_tol, a_floor)
        if flagged:
            all_passed = False
        report[greek] = GreekComparison(
            analytic=a_val,
            fd=f_val,
            abs_diff=abs_d,
            rel_diff=rel_d,
            tolerance=tol,
            flagged=flagged,
        )

    return ReconciliationReport(
        delta=report["delta"],
        gamma=report["gamma"],
        vega=report["vega"],
        theta=report["theta"],
        rho=report["rho"],
        all_passed=all_passed,
    )
