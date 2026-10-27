# Derivatives Pricing and Risk Library with LLM Agent: Project Requirements

Prepared for: Resume project for the 2027 Institutional Equity Division Full-Time Analyst Program (Tokyo), Derivatives Strategists

## 1. Purpose and Scope

This project gives a candidate concrete, defensible evidence for the core responsibilities of the role: turning mathematical formulations into production-quality code, building product and risk representations, validating them against an established reference, and exposing them through an LLM-based workflow. The deliverable is a small but rigorous Python library for pricing equity derivatives and computing risk, plus an LLM agent that converts plain-English trade descriptions into priced risk reports.

The scope is deliberately bounded. It is not a trading system, a market data platform, or a production risk engine. The goal is depth and correctness on a focused set of products and models, with clear documentation of what is and is not covered.

## 2. Alignment With the Role

Each part of the role description maps to a component of the project.

| Role requirement | Project component |
| --- | --- |
| Design and implement product and risk representations | Pricing models and products module, Greeks module |
| Mathematical formulation through production delivery | Documented math in the README, tested implementation, packaged library |
| Integrate analytics into front-office workflows | Agent layer that calls the library as a tool |
| Automation and LLM-based agentic workflows | Trade-parsing agent with tool use and structured output |
| Pricing, risk analytics and related tools | Risk report with Greeks and scenario P&L |
| Independent research experience (preferred) | Calibration study, model comparison write-up |
| Strong analytical and programming skills | Test suite, convergence analysis, benchmarks |

## 3. Deliverables

1. A Python package (installable with pip, with a pyproject.toml) implementing the pricing, Greeks, and calibration modules described below.
2. A test suite with unit tests, convergence tests, and benchmark comparisons against QuantLib.
3. An LLM agent module that parses natural-language trade descriptions, calls the pricing library as tools, and returns a structured risk summary.
4. A short technical report (3 to 6 pages, Markdown or PDF) covering the math, design decisions, validation results, and limitations.
5. A README with installation instructions, a quick-start example, and links to the technical report.
6. A demonstration notebook or script that runs end to end on a sample trade.

## 4. Functional Requirements

### 4.1 Market Data Layer

- FR-1: Load option chain data (strike, expiry, bid, ask, implied volatility if available) from CSV or a documented public source.
- FR-2: Load or specify a discount curve. A flat rate is acceptable for v1 but must be a configurable input, not hardcoded.
- FR-3: Load or specify spot, dividend yield, and any borrow cost, as explicit inputs.
- FR-4: Validate inputs: reject negative spots, non-positive times to expiry, and implied volatilities outside a sensible range, with clear error messages.

### 4.2 Products

- FR-5: European vanilla call and put.
- FR-6: Digital (cash-or-nothing) option.
- FR-7: Vertical spread built from vanillas (for example, a put spread), priced as a portfolio.
- FR-8: At least one exotic: a barrier option (knock-out or knock-in, European-style monitoring for the closed form, discrete monitoring for Monte Carlo) or an Asian option (arithmetic average, Monte Carlo).
- FR-9: A common product interface, so that the agent and the risk engine treat all products uniformly.

### 4.3 Pricing Models

- FR-10: Black-Scholes closed form for European options, including a dividend yield.
- FR-11: Heston model with at least one of: Fourier pricing via characteristic function (Lewis or Carr-Madan formulation), or Monte Carlo simulation with a discretization scheme that handles the variance process (full truncation Euler or Andersen QE).
- FR-12: Monte Carlo pricer for path-dependent products, with antithetic variates and at least one additional variance-reduction technique (control variates using the Black-Scholes price is the natural choice).
- FR-13: Model selection is explicit at pricing time. The same product can be priced under Black-Scholes or Heston without code changes to the product.

### 4.4 Risk and Greeks

- FR-14: Delta, gamma, vega, theta, and rho for vanilla options under Black-Scholes, computed analytically.
- FR-15: The same Greeks computed by finite differences (bump-and-reprice) under the same model, with configurable bump sizes.
- FR-16: A reconciliation report showing analytical versus finite-difference Greeks, with the absolute and relative differences, flagging any that exceed a tolerance.
- FR-17: Scenario analysis: P&L of a portfolio under specified spot and volatility shocks (for example, spot down 10% with vol up 5 vol points).
- FR-18: Portfolio-level aggregation of Greeks, including net delta, net vega, and notional.

### 4.5 Calibration

- FR-19: Calibrate Heston parameters to a set of market implied volatilities for a single expiry, minimizing a weighted squared error in implied volatility space (not price space).
- FR-20: Report calibration quality: residuals per strike, the optimizer's convergence status, and parameter values with reasonable bounds.
- FR-21: Calibration is optional for v1 if time is short, but the reasoning about why price-space and vol-space objectives differ should still be documented.

### 4.6 LLM Agent Layer

- FR-22: Accept a natural-language trade description, for example: "3-month 5% out-of-the-money put spread on the Nikkei, notional 100 million yen."
- FR-23: Convert the description into a structured product specification using a defined schema (product type, strikes, expiries, notional, underlying). The schema is validated before any pricing runs.
- FR-24: Expose pricing and risk functions as tools the agent can call. Tool inputs and outputs use typed schemas.
- FR-25: When required fields are missing or ambiguous (for example, no expiry, or unclear whether the strike is absolute or relative to spot), the agent asks a clarifying question rather than assuming silently. Any assumption it does make is stated in the output.
- FR-26: Return a risk summary containing the price, Greeks, scenario P&L, and a plain-English explanation of the main risk drivers.
- FR-27: Log every tool call and its arguments, so the output can be audited.

## 5. Non-Functional Requirements

### 5.1 Correctness and Validation

- NFR-1: Black-Scholes prices must match QuantLib (or a published reference) to within 1e-8 relative error for the standard test cases.
- NFR-2: Monte Carlo prices must converge to the closed-form or Fourier reference as the path count increases, with confidence intervals that contain the reference at the stated rate (for example, roughly 95% of the time).
- NFR-3: Put-call parity must hold to numerical precision across the test grid.
- NFR-4: Analytical and finite-difference Greeks must agree within documented tolerances, and the tolerances must be stated and justified.

### 5.2 Performance

- NFR-5: A single Black-Scholes price or Greek set returns in under 1 ms on a standard laptop (vectorized where applicable).
- NFR-6: A Monte Carlo price with 100,000 paths and 100 time steps returns in under 5 seconds, or the report documents the actual timing and the hardware.
- NFR-7: Portfolio risk for 100 positions returns in under 10 seconds.

### 5.3 Reproducibility

- NFR-8: All stochastic results use a fixed, documented random seed by default and accept a seed override.
- NFR-9: Dependencies are pinned in a lock file or requirements file.
- NFR-10: The benchmark and validation scripts run from a single command and regenerate the figures and tables in the technical report.

### 5.4 Code Quality

- NFR-11: Type hints on all public functions, checked with mypy or pyright.
- NFR-12: Linting and formatting with ruff or flake8 and black, enforced in continuous integration.
- NFR-13: Test coverage of at least 85% for the pricing and risk modules.
- NFR-14: No hardcoded market data, credentials, or API keys in the repository.

### 5.5 Documentation

- NFR-15: Each pricing model has a docstring or documentation page stating the assumptions, the formula or scheme, and known limitations.
- NFR-16: The README explains installation, the quick-start example, and the project's scope boundaries.

## 6. Architecture

The system has four layers, with dependencies flowing downward only.

1. Data layer: loaders and validators for option chains, curves, and market inputs. Produces immutable market-data objects.
2. Model and pricing layer: Black-Scholes, Heston (Fourier or Monte Carlo), and the Monte Carlo engine. Each model implements a common pricing interface.
3. Product and risk layer: product definitions, Greeks (analytical and bump-based), scenario engine, and portfolio aggregation.
4. Agent layer: schema definitions, the trade-parser, tool wrappers around layers 2 and 3, and the orchestration loop. This layer depends on the lower layers and never the reverse.

The separation matters for the interview narrative. The pricing code is usable without any LLM, and the agent is a thin interface on top of a tested library.

## 7. Recommended Technology Stack

- Language: Python 3.11 or later. NumPy and SciPy for numerics. Numba is optional for Monte Carlo acceleration.
- Testing: pytest, with hypothesis optional for property-based tests (put-call parity, monotonicity of option prices in strike and volatility).
- Reference library: QuantLib-Python, used only in the test and benchmark suite.
- Agent: the Anthropic API with tool use, or another LLM provider with equivalent function-calling support. Pydantic for schema validation.
- Packaging and CI: pyproject.toml, GitHub Actions for test, lint, and type checks.
- Visualization: matplotlib for convergence plots and P&L charts.

If the candidate is stronger in C++ or Rust, the pricing core can be written there with Python bindings, but this adds scope. For a first version, Python with clean structure is the more credible choice for a resume project.

## 8. Data Requirements

### 8.1 Option Data

The ideal source is Nikkei 225 index options listed on the Osaka Exchange (part of JPX). Access to historical quote data may require a paid subscription or a licensed vendor, so the candidate should check availability before committing to it.

Free or low-cost alternatives for a v1 build:

- A published sample chain from an options data provider or a cached snapshot saved to CSV with its date and source documented.
- A US index or equity option chain (for example, SPX or a large-cap stock) if Nikkei data is unavailable. The architecture is identical, and the Tokyo relevance can be restored later by swapping the data loader.
- Synthetic data generated from a known Heston parameter set, used to test calibration recovery. This is valuable regardless of other data sources, because it provides a known answer.

Data licensing must be respected. The repository should include a DATA.md file stating the source, the date of the snapshot, and the license or terms of use. Raw proprietary data should not be committed to a public repository.

### 8.2 Rates and Dividends

- A JPY discount curve is needed for Nikkei products. A flat rate (for example, the current Japanese policy rate or an approximate short-term rate) is acceptable for v1, provided it is an input and the report discusses the simplification.
- Dividend yield can be a flat assumption. Document the choice.

## 9. Milestones and Timeline

Assuming 8 to 12 hours per week of part-time effort, the project is achievable in about 8 weeks. Full-time effort compresses this to 3 to 4 weeks.

| Week | Milestone | Exit criterion |
| --- | --- | --- |
| 1 | Repository setup, data loader, input validation, Black-Scholes pricer | Black-Scholes matches QuantLib on the test grid |
| 2 | Analytical Greeks, finite-difference Greeks, reconciliation report | Greek tolerances documented and passing |
| 3 | Monte Carlo engine, antithetic and control variates | Convergence plots generated, confidence intervals validated |
| 4 | Heston model (Fourier or Monte Carlo), put-call parity and property tests | Heston prices reproduce a published or reference value |
| 5 | Product layer (vanillas, digital, spread, one exotic), portfolio aggregation, scenario engine | Portfolio risk runs end to end on sample trades |
| 6 | Agent schema, tool wrappers, trade parser | Parser handles at least 20 varied trade descriptions correctly |
| 7 | Clarification logic, audit logging, risk summary output, end-to-end demo | Demo runs from a single command |
| 8 | Technical report, README, CI, benchmark write-up, polish | Definition of done (Section 12) satisfied |

Calibration (FR-19 to FR-21) is slotted as a stretch goal in week 5 or 6 if the timeline slips. It is the most impressive optional item, so it is worth protecting if the core is on schedule.

## 10. Validation Plan

Validation is what separates this project from a tutorial. The plan has four parts.

1. Reference comparison: Black-Scholes, Greeks, and Heston outputs compared against QuantLib across a grid of strikes, maturities, and volatilities, including deep in-the-money and out-of-the-money cases.
2. Convergence study: Monte Carlo error as a function of path count and time steps, plotted on log-log axes, with the observed convergence rate compared with the theoretical rate (roughly 1/sqrt(N) for standard error).
3. Stress cases: very short maturities (a few days), very high or low volatility, and near-zero strikes. Document where finite differences become unstable and why.
4. Agent evaluation: a fixed set of at least 20 trade descriptions with expected structured outputs. Report the parse accuracy, the number of clarifying questions asked where appropriate, and any failure modes.

## 11. Risks and Mitigations

| Risk | Likelihood | Impact | Mitigation |
| --- | --- | --- | --- |
| Nikkei option data is not accessible or too expensive | High | Medium | Use a US index chain or synthetic data; keep the loader swappable |
| Heston implementation has subtle bugs | Medium | High | Validate against QuantLib and published test values; use put-call parity as a check |
| Monte Carlo is too slow in pure Python | Medium | Low | Vectorize with NumPy, or use Numba; document the timing honestly |
| Scope creep into calibration and exotics | High | Medium | Freeze scope at the end of week 4; calibration is a stretch goal |
| LLM parser makes confident errors on ambiguous inputs | High | High | Strict schema validation, mandatory clarifying questions, stated assumptions |
| Agent output is not reproducible | Medium | Medium | Log all tool calls; pin model version; keep the pricing layer deterministic |
| Finite-difference Greeks disagree with analytical ones at short maturities | High | Low | Expected behavior: document tolerances and bump-size sensitivity |

## 12. Definition of Done

The project is complete when all of the following hold.

- All must-have functional requirements (FR-1 to FR-18 and FR-22 to FR-27) are implemented and tested.
- Validation results against QuantLib are reproduced by a single script and included in the technical report.
- CI passes on a clean clone of the repository.
- The README allows a stranger to install the package and run the demo in under 10 minutes.
- The technical report states the math, the design decisions, the validation results, and at least five limitations.
- The agent evaluation set is committed, with results.
- DATA.md documents all data sources and their terms.

## 13. Repository Structure

```
deriv-risk/
  README.md
  DATA.md
  pyproject.toml
  data/                 sample or synthetic data only
  src/derivrisk/
    data/               loaders and validators
    models/             black_scholes.py, heston.py, monte_carlo.py
    products/           vanilla.py, digital.py, spread.py, exotic.py
    risk/               greeks.py, scenarios.py, portfolio.py
    calibration/        heston_calibration.py (stretch)
    agent/              schemas.py, tools.py, parser.py, orchestrator.py
  tests/
    unit/
    convergence/
    benchmarks/         QuantLib comparisons
    agent/              fixed trade-description evaluation set
  notebooks/            demo.ipynb
  report/               technical_report.md (or PDF), figures/
  .github/workflows/    ci.yml
```

## 14. Resume Bullet Options

Choose the version that matches what was actually achieved. Do not claim results that were not measured.

- Built a derivatives pricing and risk library in Python covering Black-Scholes, Heston, and Monte Carlo pricing, with analytical and finite-difference Greeks validated against QuantLib to within \[X\] basis points.
- Reduced Monte Carlo standard error by \[X\]% using antithetic variates and control variates, verified through convergence analysis.
- Developed an LLM agent that converts natural-language trade descriptions into validated product schemas, calls pricing and risk tools, and returns scenario P&L, achieving \[X\]% parse accuracy on a 20-case evaluation set.
- Calibrated Heston model parameters to implied volatility surfaces with per-strike residual reporting. (Include only if completed.)

## 15. Interview Preparation

Interviewers will probe the decisions behind the project. The candidate should be ready to explain each of the following.

- Why the Heston model: what stochastic volatility captures that Black-Scholes does not, and what the volatility smile implies about the model.
- Monte Carlo discretization: why full truncation or QE is used for the variance process, and what goes wrong with plain Euler when volatility is near zero.
- Greeks by finite difference: how bump size trades off truncation error against floating-point error, and why short maturities make the problem harder.
- Calibration: why minimizing errors in implied volatility space is preferred to price space, and what parameter identifiability problems look like.
- Agent design: why the schema is validated before pricing, why the agent asks clarifying questions, and how the candidate would test the parser for silent failures.
- Limitations: what the model ignores (jumps, stochastic rates, discrete dividends, bid-ask spreads), and what would be needed for production use.

The candidate should be able to derive the Black-Scholes delta and the put-call parity relation on a whiteboard, and explain the difference between a risk-neutral and a physical measure.

## 16. Open Decisions for the Candidate

1. Which data source is used, and whether its terms permit public release of derived results.
2. Whether the Heston implementation uses Fourier pricing or Monte Carlo as the primary method. (Fourier is faster and more precise; Monte Carlo is a natural extension of the MC engine already built.)
3. Which exotic product is included in v1.
4. Which LLM provider and model version the agent uses, and how the evaluation set is stored.
5. Whether calibration is in scope for the submitted version or reserved for a follow-up.
6. Whether the repository is public. If so, confirm that no employer-confidential material is included, and review the repository for any personal data.

## 17. Summary

The project is credible because it is narrow and checked. A small library with correct prices, documented convergence, honest reporting of where models and finite differences break down, and a carefully constrained LLM layer will serve the candidate better than a broad library with unverified results. The most important decisions are to protect validation time, to freeze scope early, and to make every claim on the resume traceable to a script in the repository.

## 18. Milestone Development Plan

Each milestone below lists the work to finish, the outputs it produces, and the exit criteria that must hold before the next milestone starts. The plan assumes the 8-week schedule in Section 9. Milestone 5 is the largest, so it is the first place to cut scope if time runs short.

### Milestone 1: Foundations and Black-Scholes (Week 1)

Objective: a working repository with a validated pricing core.

- Create the repository, pyproject.toml, linting, type checking, and an empty CI workflow.
- Build the data layer: option input schema, spot, rate, and dividend inputs, and validators for each field.
- Implement Black-Scholes call and put pricing with a continuous dividend yield, vectorized over strikes and maturities.
- Write put-call parity and boundary tests (price bounds, zero-volatility limit).
- Write the QuantLib comparison script for the standard test grid.

Deliverables: package skeleton, validated inputs, Black-Scholes module, first test suite, QuantLib comparison output.

Exit criteria: Black-Scholes matches QuantLib to 1e-8 relative error on the grid, and CI passes on a clean clone.

### Milestone 2: Greeks and Reconciliation (Week 2)

Objective: analytical and finite-difference risk sensitivities that can be checked against each other.

- Implement analytical delta, gamma, vega, theta, and rho for Black-Scholes.
- Implement bump-and-reprice Greeks with configurable bump sizes for spot, volatility, rate, and time.
- Build the reconciliation report that lists analytical versus finite-difference values, absolute and relative differences, and flags.
- Run a bump-size sensitivity study and record the bump size that gives the smallest total error.
- Document the tolerance for each Greek and the reason for it.

Deliverables: greeks module, reconciliation report generator, bump-size study table.

Exit criteria: all Greeks agree within the documented tolerances on the standard grid, and the short-maturity behavior is recorded.

### Milestone 3: Monte Carlo Engine (Week 3)

Objective: a Monte Carlo pricer that is correct, fast enough, and provably convergent.

- Implement geometric Brownian motion path generation with a fixed, overridable random seed.
- Add antithetic variates and a control variate using the Black-Scholes price of the matching vanilla.
- Price European options and a discretely monitored path-dependent product through the same interface.
- Build convergence plots of standard error against path count on log-log axes.
- Check that the reported 95% confidence intervals contain the closed-form price at roughly the nominal rate across repeated seeds.
- Measure runtime for 100,000 paths and 100 steps and record the hardware used.

Deliverables: Monte Carlo module, variance-reduction comparison table, convergence figures, timing note.

Exit criteria: prices converge to the reference, confidence interval coverage is close to nominal, and the timing target in NFR-6 is met or documented as missed with the reason.

### Milestone 4: Heston Model (Week 4)

Objective: a stochastic-volatility model that reproduces a reference value.

- Implement the Heston characteristic function and a Fourier pricer (Lewis or Carr-Madan form), or a Monte Carlo scheme with full truncation or QE if Fourier is not chosen.
- Choose and document the integration method and its truncation limits.
- Validate against a published Heston test case and against QuantLib's Heston engine.
- Add property tests: prices increase with volatility-of-variance behavior consistent with the smile, and put-call parity holds under Heston.
- Record where the Feller condition is violated in the test grid and how the scheme handles it.

Deliverables: heston module, validation table against the reference, property test suite.

Exit criteria: Heston prices match the reference within the stated tolerance, and property tests pass. Scope is frozen at the end of this week (see Section 11).

### Milestone 5: Products, Portfolio, and Scenarios (Week 5)

Objective: a product layer where every instrument is priced and risked through one interface.

- Define a common product interface with price, Greeks, and payoff methods.
- Implement the European digital option, the vertical spread, and one exotic (barrier or Asian).
- Build portfolio aggregation for net delta, net vega, and notional, with per-position breakdowns.
- Build the scenario engine for joint spot and volatility shocks, with P&L per scenario.
- Check that a spread priced as a portfolio equals the sum of its legs.
- If behind schedule, drop the exotic before cutting any risk functionality.

Deliverables: product modules, portfolio and scenario modules, sample portfolio file, scenario P&L table.

Exit criteria: a sample portfolio of at least 10 positions runs end to end, and portfolio risk completes within the NFR-7 target.

### Milestone 6: Agent Schema and Trade Parser (Week 6)

Objective: natural-language trade descriptions become validated product specifications.

- Define the trade schema with Pydantic: product type, underlying, strikes (absolute or relative to spot), expiry, notional, currency, and direction.
- Wrap pricing and risk functions as typed tool definitions with clear input and output schemas.
- Implement the parser: the LLM proposes a schema instance, and the validator accepts or rejects it before any pricing runs.
- Build a fixed evaluation set of at least 20 varied trade descriptions with expected structured outputs, including ambiguous cases.
- Record parse accuracy by field and by product type.

Deliverables: schemas, tool wrappers, parser, evaluation set with expected outputs, first accuracy report.

Exit criteria: parser output passes validation on at least 90% of the evaluation set, and every failure is classified.

### Milestone 7: Clarification, Audit, and Demo (Week 7)

Objective: the agent behaves safely on ambiguous input and every output can be audited.

- Implement clarifying questions for missing or ambiguous fields, such as no expiry or unclear strike convention.
- Require the agent to state every assumption it makes in the final output.
- Log every tool call with arguments, results, model version, and timestamp.
- Build the orchestration loop that runs parse, validate, price, risk, and summary.
- Produce the risk summary: price, Greeks, scenario P&L, and a plain-English note on main risk drivers.
- Build the end-to-end demo script that runs from one command on a sample trade.

Deliverables: orchestrator, audit log format, summary generator, demo script and sample output.

Exit criteria: the demo runs from a clean clone, and the evaluation set shows clarifying questions on the ambiguous cases.

### Milestone 8: Report, Documentation, and Release (Week 8)

Objective: a submission-ready repository and technical report.

- Write the technical report: model equations, discretization choices, validation results, design decisions, and at least five limitations.
- Generate every table and figure in the report from a single script.
- Finish the README with installation, quick start, scope boundaries, and links to the report.
- Complete DATA.md with sources, snapshot dates, and terms of use.
- Pin dependencies, confirm CI is green, and check the repository for any personal or proprietary data.
- Draft resume bullets and check that every number in them appears in the report.

Deliverables: technical report, README, DATA.md, pinned dependencies, release tag.

Exit criteria: the Definition of Done in Section 12 is satisfied, and a reviewer unfamiliar with the project can run the demo within 10 minutes.

### Stretch: Heston Calibration (Weeks 5 to 6, only if on schedule)

Objective: fit Heston parameters to a single-expiry implied volatility smile.

- Define the objective as weighted squared error in implied volatility space.
- Use bounded optimization, and test recovery of known parameters from synthetic data first.
- Report per-strike residuals, convergence status, and parameter identifiability problems.

Exit criteria: known parameters are recovered on synthetic data within a stated tolerance. Calibration to real market data is a bonus, not a requirement.

### Weekly Checkpoint

At the end of each week, record three things in a short log: what was completed, what slipped, and whether the next milestone's entry criteria are met. If two consecutive weeks slip, cut the lowest-priority item in the current milestone rather than extending the schedule.
