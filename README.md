# gasopt — Solidity Gas Optimization Analyzer

AI-powered tool that detects gas-inefficient Solidity patterns and suggests fixes with estimated savings.

## Features

- Scans `.sol` files for 16+ gas waste patterns
- Estimates gas savings per optimization
- AI-powered deep analysis via MiMo API
- Markdown and HTML report output
- Configurable severity and pattern filtering

## Installation

```bash
pip install -e .
```

## Usage

```bash
# Scan a single file
gasopt scan contracts/Token.sol

# Scan a directory
gasopt scan contracts/ --recursive

# Output as markdown report
gasopt scan contracts/Token.sol --format markdown --output report.md

# With AI analysis (requires MIMO_API_KEY)
gasopt scan contracts/Token.sol --ai

# Filter by severity
gasopt scan contracts/Token.sol --severity high,medium
```

## Gas Patterns Detected

| Pattern | Est. Savings |
|---------|-------------|
| Storage vs memory for read-only refs | ~2100 gas |
| Redundant SLOAD (cache in memory) | ~2100 gas/op |
| Struct packing | ~2000 gas/slot |
| immutable/constant for fixed state | ~2100 gas |
| calldata vs memory params | ~60 gas/param |
| Cache array length in loops | ~100 gas/iter |
| ++i vs i++ | ~5 gas/iter |
| Unchecked loop increment | ~80 gas/iter |
| Custom errors vs require strings | ~50 gas/call |
| bytes32 vs string | ~200 gas |
| Short-circuit evaluation | ~10-100 gas |
| Zero-to-storage writes | ~20000 gas |
| != 0 vs > 0 | ~3 gas |

## Environment Variables

- `MIMO_API_KEY` — MiMo API key for AI-powered analysis

## License

MIT
