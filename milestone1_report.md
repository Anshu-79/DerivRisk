# Milestone 1 Report: Foundations, Market Data, and Black-Scholes Pricing

**Library**: `derivrisk` (Derivatives Pricing and Risk Library)  
**Milestone**: Milestone 1 (Week 1)  
**Date**: October 2026  
**Status**: All Quality Gates Passed (100% coverage, 0 failures, verified on clean clone)

---

## 1. Exact Commands to Run Quality Checks

All tools run in the project virtual environment (managed by `uv` or `pip`):

```bash
# 1. Lint repository
uv run ruff check .

# 2. Check code formatting
uv run black --check .

# 3. Strict type checking
uv run mypy src

# 4. Run test suite with strict coverage enforcement
uv run pytest --cov=src/derivrisk/models --cov=src/derivrisk/data --cov-report=term-missing --cov-fail-under=95
```

---

## 2. Test Execution and Coverage Summary

| Metric | Result | Target / Requirement | Status |
| :--- | :--- | :--- | :--- |
| **Total Tests Collected** | **1,763** | - | **PASS** |
| **Passed Tests** | **1,763** | 100% | **PASS** |
| **Failed Tests** | **0** | 0 | **PASS** |
| **Coverage: `src/derivrisk/models`** | **100.00%** | $\ge 95\%$ (NFR-13) | **PASS** |
| **Coverage: `src/derivrisk/data`** | **100.00%** | $\ge 95\%$ (NFR-13) | **PASS** |
| **Total Package Coverage** | **100.00%** | $\ge 95\%$ | **PASS** |

### Breakdown by Module
```text
Name                                    Stmts   Miss  Cover   Missing
---------------------------------------------------------------------
src\derivrisk\__init__.py                   5      0   100%
src\derivrisk\data\__init__.py              4      0   100%
src\derivrisk\data\loaders.py              62      0   100%
src\derivrisk\data\market_data.py          17      0   100%
src\derivrisk\data\validators.py           72      0   100%
src\derivrisk\models\__init__.py            2      0   100%
src\derivrisk\models\black_scholes.py      41      0   100%
---------------------------------------------------------------------
TOTAL                                     203      0   100%
```

---

## 3. QuantLib Agreement Benchmark (Test E / NFR-1)

The Black-Scholes closed-form engine was validated against QuantLib's `AnalyticEuropeanEngine` across an exhaustive multi-dimensional grid:
- **Spot ($S$)**: $\{80, 100, 120\}$ (3 values)
- **Strike ($K$)**: $\{50, 70, 90, 100, 110, 130, 150\}$ (7 values)
- **Tenor ($T$)**: 7 expiries $\{7/365, 30/365, 91/365, 182/365, 365/365, 730/365, 1825/365\}$ (1 week to 5 years)
- **Volatility ($\sigma$)**: $\{0.05, 0.15, 0.3, 0.6, 0.8\}$ (5 values)
- **Risk-Free Rate ($r$)**: $\{-0.005, 0.0, 0.01, 0.05\}$ (4 values)
- **Dividend Yield ($q$)**: $\{0.0, 0.02\}$ (2 values)
- **Option Types**: Call and Put (2 values)
- **Total Pricing Cases Tested**: **11,760 distinct parameter combinations**

### Precision Results
- **Maximum Observed Relative Error**: **$8.919 \times 10^{-11}$** (for non-trivial prices $\ge 10^{-4}$). This is two orders of magnitude tighter than the required $1.0 \times 10^{-8}$ tolerance in NFR-1.
  - **Worst-Case Configuration**:
    - Spot $S = 120.0$
    - Strike $K = 90.0$
    - Tenor $T = 5.0$ years
    - Volatility $\sigma = 0.05$
    - Risk-Free Rate $r = 0.05$
    - Dividend Yield $q = 0.02$
    - Option Type = `'put'`
    - Our Price: `0.00010121229607954309`
    - QuantLib Price: `0.00010121229608857006`
    - Absolute Error: `9.027e-15`
- **Maximum Absolute Discrepancy Across All 11,760 Combinations**: **$1.723 \times 10^{-13}$** (at $S=120, K=130, T=30/365, \sigma=0.05, r=-0.005, q=0.0$, Put).
- **Tolerance Criterion**: $|C_{\text{ours}} - C_{\text{QL}}| \le \max(10^{-8} |C_{\text{QL}}|, 10^{-12})$ held for **100% of tested cases (11,760 / 11,760)**.

---

## 4. Put-Call Parity and Boundary Verification

### Put-Call Parity (Test B / NFR-3)
- Tested across the full 648-combination specification grid:
  $S \in \{50, 100, 150\}$, $K \in \{40, 100, 180\}$, $T \in \{1/52, 0.25, 1, 5\}$, $\sigma \in \{0.05, 0.2, 0.8\}$, $r \in \{-0.005, 0.0, 0.03\}$, $q \in \{0.0, 0.02\}$.
- **Maximum Observed Residual**: **$3.553 \times 10^{-14}$**
  - Worst Case: $S=150.0, K=180.0, T=0.0192308, \sigma=0.2, r=0.03, q=0.02$.
  - Required Bound: $\le 1.0 \times 10^{-10}$. Passed with margin $> 10^4$.

### Arbitrage Price Bounds (Test C)
- Verified on all 648 grid points:
  - $\max(S e^{-qT} - K e^{-rT}, 0) \le C \le S e^{-qT}$
  - $\max(K e^{-rT} - S e^{-qT}, 0) \le P \le K e^{-rT}$
- Margin of error tolerance $1.0 \times 10^{-12}$ respected across all cases without violations.

### Zero-Volatility Limit (Test D)
- Evaluated for $\sigma \in \{10^{-8}, 10^{-10}\}$ on all 648 grid points.
- Difference from discounted intrinsic value $\max(S e^{-qT} - K e^{-rT}, 0)$: **$0.0$** (bounded by $\le 1.0 \times 10^{-8}$).
- Division by zero / NaN singularity is safely prevented using regularized intrinsic branching below $\sigma\sqrt{T} \le 10^{-7}$.

### Determinism and Purity (Test F)
- Bit-identical returns verified on identical calls.
- Pure function execution verified; no input arrays or parameters mutated.

---

## 5. Clean Clone Verification Log

A clean clone test was conducted in an isolated temporary directory simulating a freshly cloned environment:

```text
Cloning into '.../derivrisk_clone_...'... done.
Resolved 25 packages in 1ms
Installed 25 packages in 2.05s
All checks passed!
12 files would be left unchanged.
Success: no issues found in 7 source files
============================= test session starts =============================
platform win32 -- Python 3.11.13, pytest-9.1.1, pluggy-1.7.0
rootdir: ...
configfile: pyproject.toml
collected 1763 items

tests/benchmarks/test_quantlib_agreement.py ....                         [  0%]
tests/unit/test_black_scholes.py ....................................... [  2%]
...
tests/unit/test_validation.py ............................               [100%]

=============================== tests coverage ================================
TOTAL: 100.00%
Required test coverage of 95% reached. Total coverage: 100.00%
============================ 1763 passed in 39.76s ============================
```

---

## 6. Specification Deviations

No deviations.
