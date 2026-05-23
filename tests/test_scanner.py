"""Tests for the scanner module."""
from pathlib import Path
import pytest
from src.scanner import scan_path, scan_file, ScanReport
from src.parser import parse_solidity

FIXTURES = Path(__file__).parent / "fixtures"


def test_scan_path_single_file():
    report = scan_path(FIXTURES / "sample.sol")
    assert len(report.results) == 1
    assert report.total_findings > 0


def test_scan_path_directory(tmp_path):
    (tmp_path / "a.sol").write_text('pragma solidity ^0.8.0; contract A { require(x > 0, "fail"); }')
    (tmp_path / "b.sol").write_text('pragma solidity ^0.8.0; contract B { require(y != 0, "fail"); }')
    report = scan_path(tmp_path)
    assert len(report.results) == 2


def test_scan_report_aggregation():
    report = scan_path(FIXTURES / "sample.sol")
    assert report.patterns_checked > 0
    assert report.total_gas_saved >= 0
    assert report.total_findings == sum(len(r.findings) for r in report.results)


def test_scan_result_gas_saved():
    sol = parse_solidity(FIXTURES / "sample.sol")
    result = scan_file(sol)
    assert result.total_gas_saved == sum(f.gas_saved for f in result.findings)
