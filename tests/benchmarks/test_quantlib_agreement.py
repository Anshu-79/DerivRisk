"""QuantLib agreement benchmark test (Test E / NFR-1).

Validates our Black-Scholes pricing core against QuantLib's AnalyticEuropeanEngine
across an extensive multi-dimensional grid of spots, strikes, expiries,
volatilities, interest rates, dividend yields, and option types.

Specification Requirements:
- Use QuantLib's AnalyticEuropeanEngine with a flat term structure for r and q
  and a flat volatility term structure.
- Use the same day count convention for both libraries and document it in a comment.
- Grid: S in {80, 100, 120}; K in {50, 70, 90, 100, 110, 130, 150};
  expiries from 1 week to 5 years (7 values); sigma in {0.05, 0.15, 0.3, 0.6, 0.8};
  r in {-0.005, 0.0, 0.01, 0.05}; q in {0.0, 0.02}; both call and put.
- For each case assert: |ours - ql| <= max(1e-8 * |ql|, 1e-12).
- The test must fail, not skip, if QuantLib is not installed.
"""

import math

import pytest

try:
    import QuantLib as ql
except ImportError:
    ql = None  # type: ignore[assignment]

from derivrisk.models.black_scholes import black_scholes_price

# Day Count Convention:
# Both QuantLib and derivrisk use the Actual/365 (Fixed) convention.
# In QuantLib, the day counter is ql.Actual365Fixed().
# In derivrisk, the time to expiry T in years is evaluated as:
# T = day_counter.yearFraction(evaluation_date, maturity_date) = days / 365.0.
# Both engines evaluate pricing on the exact same continuous yield and volatility
# curves using this exact year fraction.

GRID_S = [80.0, 100.0, 120.0]
GRID_K = [50.0, 70.0, 90.0, 100.0, 110.0, 130.0, 150.0]
GRID_DAYS = [7, 30, 91, 182, 365, 730, 1825]  # 1 week to 5 years (7 values >= 6)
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


@pytest.mark.parametrize("S", GRID_S)
def test_quantlib_agreement_across_grid(S: float) -> None:
    """Test E: QuantLib agreement test across multi-dimensional grid.

    For each case asserts: |ours - ql| <= max(1e-8 * |ql|, 1e-12).
    """
    if ql is None:
        pytest.fail(
            "QuantLib is not installed. QuantLib is a required test dependency."
        )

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
                            ql_price: float = option.NPV()

                            our_price = black_scholes_price(
                                spot=S,
                                strike=K,
                                time_to_expiry=T,
                                rate=r,
                                dividend_yield=q,
                                volatility=sigma,
                                option_type=opt_type,
                            )

                            diff = abs(our_price - ql_price)
                            tol = max(1e-8 * abs(ql_price), 1e-12)

                            assert diff <= tol, (
                                f"Agreement failure against QuantLib: "
                                f"diff={diff:.6e} > tol={tol:.6e} "
                                f"(our={our_price}, ql={ql_price}) for "
                                f"S={S}, K={K}, T={T:.6f}, days={days}, "
                                f"sigma={sigma}, r={r}, q={q}, type={opt_type}"
                            )
                            assert math.isfinite(our_price)
