"""Tests for pattern detection."""
from pathlib import Path
import pytest
from src.parser import parse_solidity
from src.scanner import scan_file
from src.patterns.base import Severity

FIXTURES = Path(__file__).parent / "fixtures"
EXAMPLES = Path(__file__).parent.parent / "examples"


def test_require_string_detected():
    sol = parse_solidity(FIXTURES / "sample.sol")
    result = scan_file(sol)
    # sample.sol has require with string messages
    require_findings = [f for f in result.findings if f.pattern_name == "require-string"]
    assert len(require_findings) >= 2


def test_gt_zero_detected():
    sol = parse_solidity(FIXTURES / "sample.sol")
    result = scan_file(sol)
    gt_findings = [f for f in result.findings if f.pattern_name == "gt-zero"]
    assert len(gt_findings) >= 1


def test_calldata_vs_memory():
    sol = parse_solidity(FIXTURES / "sample.sol")
    result = scan_file(sol)
    calldata_findings = [f for f in result.findings if f.pattern_name == "calldata-vs-memory"]
    assert len(calldata_findings) >= 1


def test_unoptimized_contract_has_many_findings():
    if not (EXAMPLES / "unoptimized.sol").exists():
        pytest.skip("Example file not found")
    sol = parse_solidity(EXAMPLES / "unoptimized.sol")
    result = scan_file(sol)
    assert len(result.findings) >= 10, f"Expected 10+ findings, got {len(result.findings)}"


def test_severity_filter():
    sol = parse_solidity(EXAMPLES / "unoptimized.sol") if (EXAMPLES / "unoptimized.sol").exists() else parse_solidity(FIXTURES / "sample.sol")
    result = scan_file(sol, severity_filter={Severity.HIGH})
    for f in result.findings:
        assert f.severity == Severity.HIGH


def test_findings_have_required_fields():
    sol = parse_solidity(FIXTURES / "sample.sol")
    result = scan_file(sol)
    for f in result.findings:
        assert f.pattern_name
        assert f.description
        assert f.suggestion
        assert f.line > 0
        assert f.gas_saved >= 0


def test_total_gas_saved_positive():
    sol = parse_solidity(FIXTURES / "sample.sol")
    result = scan_file(sol)
    assert result.total_gas_saved >= 0
