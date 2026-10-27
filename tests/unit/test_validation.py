"""Unit tests for input validation (FR-4)."""

import math
from dataclasses import FrozenInstanceError
from pathlib import Path

import numpy as np
import pytest

from derivrisk.data.loaders import OptionQuote, load_option_chain_from_csv
from derivrisk.data.market_data import MarketData
from derivrisk.data.validators import (
    MAX_VOLATILITY,
    validate_dividend_yield,
    validate_option_type,
    validate_rate,
    validate_spot,
    validate_strike,
    validate_time_to_expiry,
    validate_volatility,
)
from derivrisk.models.black_scholes import black_scholes_price


@pytest.mark.parametrize("invalid_s", [0, -1, float("nan"), float("inf")])
def test_invalid_spot(invalid_s: float) -> None:
    with pytest.raises(ValueError) as exc_info:
        validate_spot(invalid_s)
    err = str(exc_info.value).lower()
    assert "spot" in err
    assert str(invalid_s).lower() in err

    with pytest.raises(ValueError) as exc_info:
        black_scholes_price(
            spot=invalid_s,
            strike=100.0,
            time_to_expiry=1.0,
            rate=0.05,
            dividend_yield=0.02,
            volatility=0.2,
            option_type="call",
        )
    err = str(exc_info.value).lower()
    assert "spot" in err
    assert str(invalid_s).lower() in err


@pytest.mark.parametrize("invalid_k", [0, -1, float("nan"), float("inf")])
def test_invalid_strike(invalid_k: float) -> None:
    with pytest.raises(ValueError) as exc_info:
        validate_strike(invalid_k)
    err = str(exc_info.value).lower()
    assert "strike" in err
    assert str(invalid_k).lower() in err

    with pytest.raises(ValueError) as exc_info:
        black_scholes_price(
            spot=100.0,
            strike=invalid_k,
            time_to_expiry=1.0,
            rate=0.05,
            dividend_yield=0.02,
            volatility=0.2,
            option_type="call",
        )
    err = str(exc_info.value).lower()
    assert "strike" in err
    assert str(invalid_k).lower() in err


@pytest.mark.parametrize("invalid_t", [0, -0.5, float("nan"), float("inf")])
def test_invalid_time_to_expiry(invalid_t: float) -> None:
    with pytest.raises(ValueError) as exc_info:
        validate_time_to_expiry(invalid_t)
    err = str(exc_info.value).lower()
    assert "time to expiry" in err
    assert str(invalid_t).lower() in err

    with pytest.raises(ValueError) as exc_info:
        black_scholes_price(
            spot=100.0,
            strike=100.0,
            time_to_expiry=invalid_t,
            rate=0.05,
            dividend_yield=0.02,
            volatility=0.2,
            option_type="call",
        )
    err = str(exc_info.value).lower()
    assert "time to expiry" in err
    assert str(invalid_t).lower() in err


@pytest.mark.parametrize("invalid_sigma", [0, -0.1, 5.0001, float("nan"), float("inf")])
def test_invalid_volatility(invalid_sigma: float) -> None:
    with pytest.raises(ValueError) as exc_info:
        validate_volatility(invalid_sigma)
    err = str(exc_info.value).lower()
    assert "volatility" in err
    assert str(invalid_sigma).lower() in err

    with pytest.raises(ValueError) as exc_info:
        black_scholes_price(
            spot=100.0,
            strike=100.0,
            time_to_expiry=1.0,
            rate=0.05,
            dividend_yield=0.02,
            volatility=invalid_sigma,
            option_type="call",
        )
    err = str(exc_info.value).lower()
    assert "volatility" in err
    assert str(invalid_sigma).lower() in err


@pytest.mark.parametrize("invalid_opt_type", ["Call", "straddle", ""])
def test_invalid_option_type(invalid_opt_type: str) -> None:
    with pytest.raises(ValueError) as exc_info:
        validate_option_type(invalid_opt_type)
    err = str(exc_info.value)
    assert "option type" in err.lower()
    assert f"'{invalid_opt_type}'" in err

    with pytest.raises(ValueError) as exc_info:
        black_scholes_price(
            spot=100.0,
            strike=100.0,
            time_to_expiry=1.0,
            rate=0.05,
            dividend_yield=0.02,
            volatility=0.2,
            option_type=invalid_opt_type,
        )
    err = str(exc_info.value)
    assert "option type" in err.lower()
    assert f"'{invalid_opt_type}'" in err


@pytest.mark.parametrize("invalid_r", [float("nan"), float("inf")])
def test_invalid_rate(invalid_r: float) -> None:
    with pytest.raises(ValueError) as exc_info:
        validate_rate(invalid_r)
    err = str(exc_info.value).lower()
    assert "rate" in err
    assert str(invalid_r).lower() in err

    with pytest.raises(ValueError) as exc_info:
        black_scholes_price(
            spot=100.0,
            strike=100.0,
            time_to_expiry=1.0,
            rate=invalid_r,
            dividend_yield=0.02,
            volatility=0.2,
            option_type="call",
        )
    err = str(exc_info.value).lower()
    assert "rate" in err
    assert str(invalid_r).lower() in err


@pytest.mark.parametrize("invalid_q", [float("nan"), float("inf")])
def test_invalid_dividend_yield(invalid_q: float) -> None:
    with pytest.raises(ValueError) as exc_info:
        validate_dividend_yield(invalid_q)
    err = str(exc_info.value).lower()
    assert "dividend yield" in err
    assert str(invalid_q).lower() in err

    with pytest.raises(ValueError) as exc_info:
        black_scholes_price(
            spot=100.0,
            strike=100.0,
            time_to_expiry=1.0,
            rate=0.05,
            dividend_yield=invalid_q,
            volatility=0.2,
            option_type="call",
        )
    err = str(exc_info.value).lower()
    assert "dividend yield" in err
    assert str(invalid_q).lower() in err


def test_valid_boundary_values() -> None:
    # sigma = 5.0, sigma = 1e-6, r = -0.01, q = 0.0 must all be accepted
    validate_volatility(5.0)
    validate_volatility(1e-6)
    validate_rate(-0.01)
    validate_dividend_yield(0.0)

    # Validate named constant
    assert MAX_VOLATILITY == 5.0

    # Pricing with boundary values must succeed without error
    c1 = black_scholes_price(
        spot=100.0,
        strike=100.0,
        time_to_expiry=1.0,
        rate=-0.01,
        dividend_yield=0.0,
        volatility=5.0,
        option_type="call",
    )
    assert math.isfinite(c1)
    assert c1 > 0.0

    c2 = black_scholes_price(
        spot=100.0,
        strike=100.0,
        time_to_expiry=1.0,
        rate=-0.01,
        dividend_yield=0.0,
        volatility=1e-6,
        option_type="call",
    )
    assert math.isfinite(c2)
    assert c2 >= 0.0


def test_array_validation_rejection() -> None:
    # Array with one non-finite or invalid element should raise ValueError
    arr_with_neg = np.array([100.0, -50.0, 120.0])
    with pytest.raises(ValueError) as exc_info:
        validate_spot(arr_with_neg)
    assert "spot" in str(exc_info.value).lower()
    assert "-50.0" in str(exc_info.value)

    arr_with_nan = np.array([0.1, np.nan, 0.3])
    with pytest.raises(ValueError) as exc_info:
        validate_volatility(arr_with_nan)
    assert "volatility" in str(exc_info.value).lower()
    assert "nan" in str(exc_info.value).lower()


def test_market_data_immutability_and_validation() -> None:
    md = MarketData(spot=100.0, rate=0.03, dividend_yield=0.01)
    assert md.spot == 100.0
    assert md.rate == 0.03
    assert md.dividend_yield == 0.01
    assert md.discount_curve is None

    # Frozen dataclass mutation must raise FrozenInstanceError
    with pytest.raises(FrozenInstanceError):
        md.spot = 105.0  # type: ignore[misc]

    # Invalid input at construction must raise ValueError
    with pytest.raises(ValueError):
        MarketData(spot=-10.0, rate=0.03, dividend_yield=0.01)

    with pytest.raises(ValueError):
        MarketData(spot=100.0, rate=float("inf"), dividend_yield=0.01)


def test_option_quote_and_csv_loader(tmp_path: Path) -> None:
    csv_file = tmp_path / "chain.csv"
    csv_file.write_text(
        "strike,time_to_expiry,option_type,bid,ask,implied_volatility\n"
        "100.0,0.5,call,5.0,5.2,0.2\n"
        "105.0,0.5,put,6.1,6.3,\n",
        encoding="utf-8",
    )

    quotes = load_option_chain_from_csv(csv_file)
    assert len(quotes) == 2
    assert quotes[0].strike == 100.0
    assert quotes[0].option_type == "call"
    assert quotes[0].bid == 5.0
    assert quotes[0].ask == 5.2
    assert quotes[0].implied_volatility == 0.2

    assert quotes[1].strike == 105.0
    assert quotes[1].option_type == "put"
    assert quotes[1].implied_volatility is None

    # Missing file
    with pytest.raises(FileNotFoundError):
        load_option_chain_from_csv(tmp_path / "nonexistent.csv")

    # Missing required header
    bad_header_csv = tmp_path / "bad_header.csv"
    bad_header_csv.write_text(
        "strike,time_to_expiry,bid,ask\n100.0,0.5,5.0,5.2\n", encoding="utf-8"
    )
    with pytest.raises(ValueError) as exc_info:
        load_option_chain_from_csv(bad_header_csv)
    assert "missing required csv columns" in str(exc_info.value).lower()

    # Empty file
    empty_csv = tmp_path / "empty.csv"
    empty_csv.write_text("", encoding="utf-8")
    with pytest.raises(ValueError) as exc_info:
        load_option_chain_from_csv(empty_csv)
    assert "empty" in str(exc_info.value).lower()

    # Test open text stream (e.g. io.StringIO)
    import io

    stream = io.StringIO(
        "strike,time_to_expiry,option_type,bid,ask\n" "100.0,1.0,call,10.0,10.5\n"
    )
    stream_quotes = load_option_chain_from_csv(stream)
    assert len(stream_quotes) == 1
    assert stream_quotes[0].strike == 100.0

    # Malformed row (non-numeric strike)
    bad_row_csv = tmp_path / "bad_row.csv"
    bad_row_csv.write_text(
        "strike,time_to_expiry,option_type,bid,ask\n" "abc,1.0,call,10.0,10.5\n",
        encoding="utf-8",
    )
    with pytest.raises(ValueError) as exc_info:
        load_option_chain_from_csv(bad_row_csv)
    assert "error parsing row 2" in str(exc_info.value).lower()

    # Invalid quote attributes (bid < 0 or ask < bid)
    with pytest.raises(ValueError):
        OptionQuote(100.0, 1.0, "call", bid=-1.0, ask=2.0)
    with pytest.raises(ValueError):
        OptionQuote(100.0, 1.0, "call", bid=5.0, ask=4.0)
