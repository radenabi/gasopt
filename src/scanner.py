"""Main scanner orchestrator."""
from __future__ import annotations
from pathlib import Path
from dataclasses import dataclass, field
from typing import List

from .parser import parse_solidity, find_solidity_files, SolidityFile
from .patterns import ALL_PATTERNS
from .patterns.base import Finding, Severity, PatternResult


@dataclass
class ScanResult:
    file_path: str
    contract_name: str | None
    pragma: str | None
    findings: List[Finding] = field(default_factory=list)
    total_gas_saved: int = 0

    def __post_init__(self):
        self.total_gas_saved = sum(f.gas_saved for f in self.findings)


@dataclass
class ScanReport:
    results: List[ScanResult] = field(default_factory=list)
    patterns_checked: int = 0

    @property
    def total_findings(self) -> int:
        return sum(len(r.findings) for r in self.results)

    @property
    def total_gas_saved(self) -> int:
        return sum(r.total_gas_saved for r in self.results)


def scan_file(
    sol_file: SolidityFile,
    patterns: list | None = None,
    severity_filter: set[Severity] | None = None,
) -> ScanResult:
    """Scan a single Solidity file for gas optimization patterns."""
    patterns = patterns or ALL_PATTERNS
    findings = []

    for pattern in patterns:
        if severity_filter and pattern.severity not in severity_filter:
            continue
        result: PatternResult = pattern.check(sol_file.lines, sol_file.content)
        findings.extend(result.findings)

    # Sort by line number
    findings.sort(key=lambda f: (f.line, f.column))

    return ScanResult(
        file_path=str(sol_file.path),
        contract_name=sol_file.contract_name,
        pragma=sol_file.pragma,
        findings=findings,
    )


def scan_path(
    path: Path,
    recursive: bool = False,
    patterns: list | None = None,
    severity_filter: set[Severity] | None = None,
) -> ScanReport:
    """Scan all .sol files at the given path."""
    files = find_solidity_files(path, recursive=recursive)
    report = ScanReport(patterns_checked=len(patterns or ALL_PATTERNS))

    for sol_path in files:
        sol_file = parse_solidity(sol_path)
        result = scan_file(sol_file, patterns=patterns, severity_filter=severity_filter)
        report.results.append(result)

    return report
