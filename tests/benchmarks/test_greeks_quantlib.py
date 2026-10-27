"""Benchmark test comparing analytical Black-Scholes Greeks against QuantLib (Test A).

Validated against QuantLib AnalyticEuropeanEngine across the Milestone 1 Test E grid
for both call and put options.

Conventions & Conversions:
- Day counter: Actual/365 Fixed (ql.Actual365Fixed).
  Time to expiry T = days / 365.0.
- Delta: native agreement.
- Gamma: native agreement.
- Vega: native agreement (QuantLib AnalyticEuropeanEngine calculates vega
  per 1.0 unit of vol).
- Theta: option.thetaPerDay() * 365.0 or option.theta().
- Rho: native agreement (QuantLib AnalyticEuropeanEngine calculates rho
  per 1.0 unit of rate).

Tolerances:
- Delta: rel_tol 1e-6, abs_floor 1e-8
- Gamma: rel_tol 1e-4, abs_floor 1e-8
- Vega: rel_tol 1e-6, abs_floor 1e-8
- Theta: rel_tol 1e-4, abs_floor 1e-6
- Rho: rel_tol 1e-6, abs_floor 1e-8
"""

import math

import pytest

try:
    import QuantLib as ql
except ImportError:
    ql = None  # type: ignore[assignment]

from derivrisk.risk.greeks import (
    black_scholes_delta,
    black_scholes_gamma,
    black_scholes_rho,
    black_scholes_theta,
    black_scholes_vega,
)

GRID_S = [80.0, 100.0, 120.0]
GRID_K = [50.0, 70.0, 90.0, 100.0, 110.0, 130.0, 150.0]
GRID_DAYS = [7, 30, 91, 182, 365, 730, 1825]  # 1 week to 5 years (7 values)
GRID_SIGMA = [0.05, 0.15, 0.3, 0.6, 0.8]
GRID_R = [-0.005, 0.0, 0.01, 0.05]
GRID_Q = [0.0, 0.02]
GRID_TYPES = ["call", "put"]


def test_quantlib_installed() -> None:
    """Ensure QuantLib is installed. Must fail, not skip, if missing."""
    if ql is None:
        pytest.fail(
            "QuantLib is not installed. QuantLib is a required test dependency."
        )


def test_quantlib_conversion_single_case() -> None:
    """Verify each conversion on one known case before running the grid."""
    if ql is None:
        pytest.fail("QuantLib is not installed.")

    today = ql.Date(1, 1, 2026)
    ql.Settings.instance().evaluationDate = today
    day_counter = ql.Actual365Fixed()

    S, K, days, sigma, r, q = 100.0, 100.0, 365, 0.2, 0.05, 0.02
    spot_handle = ql.QuoteHandle(ql.SimpleQuote(S))
    r_ts = ql.YieldTermStructureHandle(ql.FlatForward(today, r, day_counter))
    q_ts = ql.YieldTermStructureHandle(ql.FlatForward(today, q, day_counter))
    vol_ts = ql.BlackVolTermStructureHandle(
        ql.BlackConstantVol(today, ql.NullCalendar(), sigma, day_counter)
    )
    bsm = ql.BlackScholesMertonProcess(spot_handle, q_ts, r_ts, vol_ts)
    engine = ql.AnalyticEuropeanEngine(bsm)

    maturity = today + days
    T = day_counter.yearFraction(today, maturity)
    exercise = ql.EuropeanExercise(maturity)
    payoff = ql.PlainVanillaPayoff(ql.Option.Call, K)
    option = ql.VanillaOption(payoff, exercise)
    option.setPricingEngine(engine)

    # Our analytic Greeks
    our_delta = black_scholes_delta(S, K, T, r, q, sigma, "call")
    our_gamma = black_scholes_gamma(S, K, T, r, q, sigma, "call")
    our_vega = black_scholes_vega(S, K, T, r, q, sigma, "call")
    our_theta = black_scholes_theta(S, K, T, r, q, sigma, "call")
    our_rho = black_scholes_rho(S, K, T, r, q, sigma, "call")

    ql_delta = option.delta()
    ql_gamma = option.gamma()
    ql_vega = option.vega()
    ql_theta = option.thetaPerDay() * 365.0
    ql_rho = option.rho()

    assert abs(our_delta - ql_delta) <= 1e-10
    assert abs(our_gamma - ql_gamma) <= 1e-10
    assert abs(our_vega - ql_vega) <= 1e-10
    assert abs(our_theta - ql_theta) <= 1e-10
    assert abs(our_rho - ql_rho) <= 1e-10


@pytest.mark.parametrize("S", GRID_S)
def test_greeks_quantlib_agreement_grid(S: float) -> None:
    """Compare analytical Greeks against QuantLib across the Test E grid."""
    if ql is None:
        pytest.fail("QuantLib is not installed.")

    today = ql.Date(1, 1, 2026)
    ql.Settings.instance().evaluationDate = today
    day_counter = ql.Actual365Fixed()
    spot_handle = ql.QuoteHandle(ql.SimpleQuote(S))

    for r in GRID_R:
        r_ts = ql.YieldTermStructureHandle(ql.FlatForward(today, r, day_counter))
        for q in GRID_Q:
            q_ts = ql.YieldTermStructureHandle(ql.FlatForward(today, q, day_counter))
            for sigma in GRID_SIGMA:
                vol_ts = ql.BlackVolTermStructureHandle(
                    ql.BlackConstantVol(today, ql.NullCalendar(), sigma, day_counter)
                )
                bsm = ql.BlackScholesMertonProcess(spot_handle, q_ts, r_ts, vol_ts)
                engine = ql.AnalyticEuropeanEngine(bsm)

                for days in GRID_DAYS:
                    maturity = today + days
                    T = day_counter.yearFraction(today, maturity)
                    exercise = ql.EuropeanExercise(maturity)

                    for K in GRID_K:
                        for opt_type in GRID_TYPES:
                            ql_type = (
                                ql.Option.Call if opt_type == "call" else ql.Option.Put
                            )
                            payoff = ql.PlainVanillaPayoff(ql_type, K)
                            option = ql.VanillaOption(payoff, exercise)
                            option.setPricingEngine(engine)

                            our_delta = black_scholes_delta(
                                S, K, T, r, q, sigma, opt_type
                            )
                            our_gamma = black_scholes_gamma(
                                S, K, T, r, q, sigma, opt_type
                            )
                            our_vega = black_scholes_vega(
                                S, K, T, r, q, sigma, opt_type
                            )
                            our_theta = black_scholes_theta(
                                S, K, T, r, q, sigma, opt_type
                            )
                            our_rho = black_scholes_rho(S, K, T, r, q, sigma, opt_type)

                            ql_delta = option.delta()
                            ql_gamma = option.gamma()
                            ql_vega = option.vega()
                            ql_theta = option.thetaPerDay() * 365.0
                            ql_rho = option.rho()

                            evals = [
                                ("delta", our_delta, ql_delta, 1e-6, 1e-8),
                                ("gamma", our_gamma, ql_gamma, 1e-4, 1e-8),
                                ("vega", our_vega, ql_vega, 1e-6, 1e-8),
                                ("theta", our_theta, ql_theta, 1e-4, 1e-6),
                                ("rho", our_rho, ql_rho, 1e-6, 1e-8),
                            ]

                            for name, our_v, ql_v, rel_tol, abs_fl in evals:
                                diff = abs(our_v - ql_v)
                                tol = max(abs_fl, rel_tol * abs(ql_v))
                                assert diff <= tol, (
                                    f"QuantLib failure {name}: "
                                    f"diff={diff:.6e} > tol={tol:.6e} "
                                    f"(our={our_v}, ql={ql_v}) at S={S}, "
                                    f"K={K}, T={T:.6f}, sigma={sigma}, "
                                    f"r={r}, q={q}, opt={opt_type}"
                                )
                                assert math.isfinite(our_v)
