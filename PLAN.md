# GasOpt — Solidity Gas Optimization Analyzer

> AI-Powered tool that detects gas-inefficient Solidity patterns and suggests fixes with estimated savings.

**Goal:** A CLI tool that scans `.sol` files, detects 15+ common gas waste patterns, outputs a detailed report with fix suggestions and estimated gas savings per optimization.

**Architecture:**
- Pattern-based static analysis engine (regex + AST-lite parsing)
- MiMo API integration for AI-powered deep analysis of complex patterns
- CLI interface with markdown/HTML report output
- Configurable severity levels and pattern enable/disable

**Tech Stack:** Python 3.11+, Click (CLI), Rich (terminal output), MiMo API (AI analysis), pytest (testing)

---

## Gas Patterns to Detect

| # | Pattern | Category | Est. Savings |
|---|---------|----------|-------------|
| 1 | `storage` vs `memory` for read-only ref | Storage | ~2100 gas |
| 2 | Redundant SLOAD (cache in memory) | Storage | ~2100 gas/op |
| 3 | Pack structs (slot optimization) | Storage | ~2000 gas/slot |
| 4 | Use `immutable`/`constant` for fixed state | Storage | ~2100 gas |
| 5 | `calldata` vs `memory` for external fn params | Memory | ~60 gas/param |
| 6 | Loop: cache array length | Loops | ~100 gas/iter |
| 7 | Loop: `++i` vs `i++` | Loops | ~5 gas/iter |
| 8 | Loop: unchecked increment | Loops | ~80 gas/iter |
| 9 | `require` string → custom errors | Error | ~50 gas/call |
| 10 | `bytes32` vs `string` for short data | Type | ~200 gas |
| 11 | Short-circuit evaluation order | Logic | ~10-100 gas |
| 12 | Avoid zero-to-storage writes | Storage | ~20000 gas |
| 13 | Use `!= 0` instead of `> 0` | Comparison | ~3 gas |
| 14 | External vs public for large contracts | Function | ~varies |
| 15 | `mapping` vs `array` for lookups | Data | ~varies |
| 16 | Batch operations vs individual calls | External | ~varies |

---

## Project Structure

```
gas-optimizer/
├── src/
│   ├── __init__.py
│   ├── cli.py              # Click CLI entry point
│   ├── scanner.py          # Main scanner orchestrator
│   ├── parser.py           # Solidity file parser
│   ├── patterns/
│   │   ├── __init__.py
│   │   ├── base.py         # Base pattern class
│   │   ├── storage.py      # Storage optimization patterns
│   │   ├── loops.py        # Loop optimization patterns
│   │   ├── memory.py       # Memory optimization patterns
│   │   ├── errors.py       # Error handling patterns
│   │   └── general.py      # General gas patterns
│   ├── ai_analyzer.py      # MiMo API integration
│   └── reporter.py         # Report generation (markdown/HTML)
├── tests/
│   ├── __init__.py
│   ├── test_parser.py
│   ├── test_patterns.py
│   ├── test_scanner.py
│   └── fixtures/
│       └── sample.sol
├── examples/
│   └── unoptimized.sol     # Example contract with gas issues
├── pyproject.toml
├── README.md
└── PLAN.md
```
