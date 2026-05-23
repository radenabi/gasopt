"""Memory optimization patterns."""
from __future__ import annotations
from typing import List
import re
from .base import BasePattern, PatternResult, Category, Severity


class CalldataVsMemoryPattern(BasePattern):
    """Detect external function params using memory instead of calldata."""
    name = "calldata-vs-memory"
    description = "External function uses 'memory' for read-only params — use 'calldata' to save ~60 gas/param"
    category = Category.MEMORY
    severity = Severity.MEDIUM
    estimated_savings = "~60 gas per parameter"
    gas_saved = 60

    def check(self, lines: List[str], file_content: str) -> PatternResult:
        result = PatternResult()
        # Match external/public functions with memory params
        fn_pattern = r'function\s+\w+\s*\(([^)]*)\)\s+(?:external|public)'
        for m in re.finditer(fn_pattern, file_content, re.DOTALL):
            params = m.group(1)
            fn_start = self._line_number(file_content, m.start())
            # Find memory params
            mem_params = re.findall(
                r'(string|bytes|\w+\[\])\s+memory\s+(\w+)',
                params,
            )
            for ptype, pname in mem_params:
                result.findings.append(self._make_finding(
                    fn_start,
                    f"function ...({ptype} memory {pname})",
                    f"Parameter '{pname}' of type '{ptype}' uses 'memory' in external function. "
                    f"External functions read from calldata directly — 'memory' forces an extra copy.",
                    f"Change to `{ptype} calldata {pname}` — saves ~60 gas and the parameter "
                    f"is read-only in most cases.",
                ))
        return result


class Bytes32VsStringPattern(BasePattern):
    """Detect use of string where bytes32 would be more gas-efficient."""
    name = "bytes32-vs-string"
    description = "Short string stored as 'string' — bytes32 is cheaper for <=32 byte data"
    category = Category.MEMORY
    severity = Severity.LOW
    estimated_savings = "~200 gas per operation"
    gas_saved = 200

    def check(self, lines: List[str], file_content: str) -> PatternResult:
        result = PatternResult()
        # Find string state variables (not in function params)
        pattern = r'^\s+(?:public\s+|private\s+|internal\s+)?string\s+(?:public\s+|private\s+|internal\s+)?(\w+)\s*;'
        for m in re.finditer(pattern, file_content, re.MULTILINE):
            var_name = m.group(1)
            line = self._line_number(file_content, m.start())
            result.findings.append(self._make_finding(
                line,
                m.group(0).strip(),
                f"State variable '{var_name}' is a 'string'. If it holds <=32 bytes, "
                f"'bytes32' is cheaper to read/write (no pointer indirection).",
                f"If '{var_name}' is always <=32 bytes, use `bytes32 {var_name}` instead. "
                f"Saves ~200 gas per SLOAD/SSTORE due to avoiding pointer dereference.",
            ))
        return result


MEMORY_PATTERNS = [
    CalldataVsMemoryPattern(),
    Bytes32VsStringPattern(),
]
