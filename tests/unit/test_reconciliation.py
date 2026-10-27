"""Unit tests for reconciliation module (Test D).

Tests:
- An injected delta error of 1e-3 relative is flagged
- A correct input is not flagged
- An analytic value of 0 uses the ABS_FLOOR branch without division by zero
"""

from derivrisk.risk.reconciliation import (
    ABS_FLOOR_DELTA,
    REL_TOL_DELTA,
    check_greek_tolerance,
    reconcile_greeks,
)


def test_injected_delta_error_is_flagged() -> None:
    """An injected delta error of 1e-3 relative is flagged."""
    analytic_delta = 0.5
    # Inject 1e-3 relative error (error = 5e-4 >> tol = 1e-6 * 0.5 = 5e-7)
    corrupted_fd_delta = analytic_delta * (1.0 + 1e-3)

    abs_diff, rel_diff, tol, flagged = check_greek_tolerance(
        analytic=analytic_delta,
        fd=corrupted_fd_delta,
        rel_tol=REL_TOL_DELTA,
        abs_floor=ABS_FLOOR_DELTA,
    )

    assert flagged is True
    assert abs(rel_diff - 1e-3) <= 1e-12
    assert abs_diff > tol


def test_correct_input_is_not_flagged() -> None:
    """A correct input within tolerance is not flagged."""
    analytic = {
        "delta": 0.5,
        "gamma": 0.02,
        "vega": 25.0,
        "theta": -5.0,
        "rho": 30.0,
    }
    # Perturb each by 1e-7 relative (below 1e-6 / 1e-4 relative tolerances)
    fd = {k: v * (1.0 + 1e-7) for k, v in analytic.items()}

    report = reconcile_greeks(
        analytic_greeks=analytic,
        fd_greeks=fd,
        h_spot_gamma=0.1,
        max_price_gamma=10.0,
    )

    assert report["all_passed"] is True
    for greek in ["delta", "gamma", "vega", "theta", "rho"]:
        assert report[greek]["flagged"] is False  # type: ignore[literal-required]


def test_analytic_value_zero_uses_abs_floor_without_zero_division() -> None:
    """An analytic value of 0 uses the ABS_FLOOR branch without division by zero."""
    analytic_val = 0.0

    # 1. FD within absolute floor
    fd_within = 0.5 * ABS_FLOOR_DELTA
    abs_d, rel_d, tol, flagged = check_greek_tolerance(
        analytic=analytic_val,
        fd=fd_within,
        rel_tol=REL_TOL_DELTA,
        abs_floor=ABS_FLOOR_DELTA,
    )
    assert flagged is False
    assert tol == ABS_FLOOR_DELTA
    assert rel_d == float("inf") or rel_d == 0.0

    # 2. FD exactly zero
    abs_d, rel_d, tol, flagged = check_greek_tolerance(
        analytic=analytic_val,
        fd=0.0,
        rel_tol=REL_TOL_DELTA,
        abs_floor=ABS_FLOOR_DELTA,
    )
    assert flagged is False
    assert rel_d == 0.0

    # 3. FD exceeding absolute floor
    fd_outside = 2.0 * ABS_FLOOR_DELTA
    abs_d, rel_d, tol, flagged = check_greek_tolerance(
        analytic=analytic_val,
        fd=fd_outside,
        rel_tol=REL_TOL_DELTA,
        abs_floor=ABS_FLOOR_DELTA,
    )
    assert flagged is True
    assert tol == ABS_FLOOR_DELTA
