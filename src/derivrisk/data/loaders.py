"""Market data loaders for option chains and quotes."""

from __future__ import annotations

import csv
from dataclasses import dataclass
from pathlib import Path
from typing import TextIO

from derivrisk.data.validators import (
    validate_option_type,
    validate_strike,
    validate_time_to_expiry,
    validate_volatility,
)


@dataclass(frozen=True)
class OptionQuote:
    """Represents a single option contract quote.

    Attributes:
        strike: Option strike price (> 0).
        time_to_expiry: Time to expiration in years (> 0).
        option_type: Exactly 'call' or 'put'.
        bid: Market bid price (>= 0).
        ask: Market ask price (>= bid).
        implied_volatility: Optional implied volatility (0 < sigma <= 5.0).
    """

    strike: float
    time_to_expiry: float
    option_type: str
    bid: float
    ask: float
    implied_volatility: float | None = None

    def __post_init__(self) -> None:
        object.__setattr__(self, "strike", float(self.strike))
        object.__setattr__(self, "time_to_expiry", float(self.time_to_expiry))
        object.__setattr__(self, "bid", float(self.bid))
        object.__setattr__(self, "ask", float(self.ask))
        if self.implied_volatility is not None:
            object.__setattr__(
                self, "implied_volatility", float(self.implied_volatility)
            )

        validate_strike(self.strike)
        validate_time_to_expiry(self.time_to_expiry)
        validate_option_type(self.option_type)

        if self.bid < 0.0:
            raise ValueError(
                f"Invalid bid price: {self.bid}. Bid price must be non-negative."
            )
        if self.ask < self.bid:
            raise ValueError(
                f"Invalid ask price: {self.ask}. "
                f"Ask price cannot be less than bid price {self.bid}."
            )
        if self.implied_volatility is not None:
            validate_volatility(self.implied_volatility)


def load_option_chain_from_csv(source: str | Path | TextIO) -> list[OptionQuote]:
    """Load option chain quotes from a CSV source.

    The CSV must contain headers: 'strike', 'time_to_expiry', 'option_type',
    'bid', 'ask'. An optional 'implied_volatility' header is also parsed.

    Args:
        source: Path to CSV file or open text stream.

    Returns:
        List of validated OptionQuote instances.

    Raises:
        FileNotFoundError: If the specified file does not exist.
        ValueError: If required columns are missing or values are malformed.
    """
    required_columns = {"strike", "time_to_expiry", "option_type", "bid", "ask"}

    if isinstance(source, (str, Path)):
        path = Path(source)
        if not path.is_file():
            raise FileNotFoundError(f"Option data file not found: {path}")
        with open(path, encoding="utf-8") as f:
            return _parse_csv_stream(f, required_columns)
    else:
        return _parse_csv_stream(source, required_columns)


def _parse_csv_stream(stream: TextIO, required_columns: set[str]) -> list[OptionQuote]:
    reader = csv.DictReader(stream)
    if reader.fieldnames is None:
        raise ValueError("CSV source is empty or missing header line.")

    field_set = {col.strip() for col in reader.fieldnames if col}
    missing = required_columns - field_set
    if missing:
        raise ValueError(f"Missing required CSV columns: {sorted(missing)}")

    quotes: list[OptionQuote] = []
    for row_idx, row in enumerate(reader, start=2):
        try:
            strike = float(row["strike"])
            time_to_expiry = float(row["time_to_expiry"])
            option_type = row["option_type"].strip()
            bid = float(row["bid"])
            ask = float(row["ask"])
            iv_raw = row.get("implied_volatility")
            iv = (
                float(iv_raw) if (iv_raw is not None and iv_raw.strip() != "") else None
            )

            quote = OptionQuote(
                strike=strike,
                time_to_expiry=time_to_expiry,
                option_type=option_type,
                bid=bid,
                ask=ask,
                implied_volatility=iv,
            )
            quotes.append(quote)
        except (ValueError, KeyError) as e:
            raise ValueError(f"Error parsing row {row_idx}: {e}") from e

    return quotes
