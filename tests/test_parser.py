"""Tests for the parser module."""
from pathlib import Path
import pytest
from src.parser import parse_solidity, find_solidity_files

FIXTURES = Path(__file__).parent / "fixtures"


def test_parse_solidity_extracts_pragma():
    sol = parse_solidity(FIXTURES / "sample.sol")
    assert sol.pragma == "pragma solidity ^0.8.19"


def test_parse_solidity_extracts_contract_name():
    sol = parse_solidity(FIXTURES / "sample.sol")
    assert sol.contract_name == "TestContract"


def test_parse_solidity_lines():
    sol = parse_solidity(FIXTURES / "sample.sol")
    assert len(sol.lines) > 0
    assert "contract TestContract" in sol.content


def test_find_solidity_files_single(tmp_path):
    f = tmp_path / "test.sol"
    f.write_text("pragma solidity ^0.8.0;")
    result = find_solidity_files(f)
    assert len(result) == 1


def test_find_solidity_files_directory(tmp_path):
    (tmp_path / "a.sol").write_text("// a")
    (tmp_path / "b.sol").write_text("// b")
    (tmp_path / "c.txt").write_text("// not sol")
    result = find_solidity_files(tmp_path)
    assert len(result) == 2


def test_find_solidity_files_recursive(tmp_path):
    sub = tmp_path / "contracts"
    sub.mkdir()
    (sub / "deep.sol").write_text("// deep")
    (tmp_path / "root.sol").write_text("// root")
    result = find_solidity_files(tmp_path, recursive=True)
    assert len(result) == 2
