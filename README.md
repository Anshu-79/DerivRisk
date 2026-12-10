# Derivatives Pricing and Risk Library (`Derivrisk`)

A Python library for equity derivatives pricing, risk measurement, and model validation.

## Scope Boundaries

### In Scope for Milestone 1
- **Foundations & Packaging**: Strict typing (`mypy --strict`), pinned dependencies, linting (`ruff`), formatting (`black`), and CI automation.
- **Market Data & Validation (FR-1 to FR-4)**: Immutable market data structures (`MarketData`) and input validators enforcing domain boundaries (e.g., positive spots and strikes, positive maturities, volatility bounds, valid option types, rejection of non-finite numbers).
- **Black-Scholes Pricing Core (FR-10)**: Vectorized Black-Scholes European pricing for call and put options with continuous dividend yields.
- **Verification & Benchmarks (NFR-1, NFR-3)**:
  - Unit tests verifying input validation, put-call parity, no-arbitrage price bounds, zero-volatility limits, and pricer determinism.
  - Benchmark comparisons against QuantLib's `AnalyticEuropeanEngine` across multi-dimensional test grids.

### Out of Scope for Milestone 1 (Planned for Later Milestones)
- Analytical and bump-and-reprice Greeks (Milestone 2).
- Monte Carlo pricing engine with variance reduction (Milestone 3).
- Heston stochastic volatility model and Fourier pricing (Milestone 4).
- Multi-product payoff hierarchy, barrier/Asian exotics, portfolio risk, and scenario analysis (Milestone 5).
- LLM trade-parsing agent, tool schemas, and interactive clarification loop (Milestones 6 & 7).
- Full user documentation, notebooks, and calibration study (Milestone 8).

## Installation

### Prerequisites
- Python 3.11 or later
- [uv](https://docs.astral.sh/uv/) (recommended) or `pip`

### Install from Source
Using `uv`:
```bash
uv sync --all-groups
```

Or using standard `pip`:
```bash
pip install -e ".[dev]"
```

## Running Quality Checks
- **Tests & Coverage**:
  ```bash
  uv run pytest --cov=src/derivrisk --cov-report=term-missing
  ```
- **Linting & Formatting**:
  ```bash
  uv run ruff check .
  uv run black --check .
  ```
- **Type Checking**:
  ```bash
  uv run mypy src
  ```
