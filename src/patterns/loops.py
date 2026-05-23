"""Loop optimization patterns."""
from __future__ import annotations
from typing import List
import re
from .base import BasePattern, PatternResult, Category, Severity


class CacheArrayLengthPattern(BasePattern):
    """Detect loops that read array.length on each iteration."""
    name = "cache-array-length"
    description = "Array .length read in loop condition — cache it to save ~100 gas/iteration"
    category = Category.LOOP
    severity = Severity.MEDIUM
    estimated_savings = "~100 gas per iteration"
    gas_saved = 100

    def check(self, lines: List[str], file_content: str) -> PatternResult:
        result = PatternResult()
        # Match: for (...; i < arr.length; ...) or i <= arr.length
        pattern = r'for\s*\([^;]*;\s*\w+\s*[<>=!]+\s*(\w+)\.length\s*;'
        for m in re.finditer(pattern, file_content):
            arr_name = m.group(1)
            line = self._line_number(file_content, m.start())
            result.findings.append(self._make_finding(
                line,
                m.group(0).strip()[:80],
                f"Array '{arr_name}.length' is read every iteration. MLOAD costs ~3 gas vs "
                f"MSTORE after first read, but the overhead compounds over iterations.",
                f"Cache length: `uint256 len = {arr_name}.length;` before the loop, "
                f"use `len` in the condition.",
            ))
        return result


class PostIncrementPattern(BasePattern):
    """Detect i++ in for loops — ++i saves gas."""
    name = "pre-increment"
    description = "Post-increment (i++) in loop — use pre-increment (++i) to save ~5 gas/iteration"
    category = Category.LOOP
    severity = Severity.LOW
    estimated_savings = "~5 gas per iteration"
    gas_saved = 5

    def check(self, lines: List[str], file_content: str) -> PatternResult:
        result = PatternResult()
        pattern = r'for\s*\([^;]*;\s*[^;]*;\s*(\w+)\+\+\s*\)'
        for m in re.finditer(pattern, file_content):
            var = m.group(1)
            line = self._line_number(file_content, m.start())
            result.findings.append(self._make_finding(
                line,
                m.group(0).strip()[:80],
                f"Post-increment `{var}++` creates a temporary copy. "
                f"Pre-increment `++{var}` avoids this overhead.",
                f"Replace `{var}++` with `++{var}` in the for-loop update.",
            ))
        return result


class UncheckedIncrementPattern(BasePattern):
    """Detect loop increments that could use unchecked { ++i }."""
    name = "unchecked-increment"
    description = "Loop increment has built-in overflow check — use unchecked to save ~80 gas/iteration"
    category = Category.LOOP
    severity = Severity.MEDIUM
    estimated_savings = "~80 gas per iteration"
    gas_saved = 80

    def check(self, lines: List[str], file_content: str) -> PatternResult:
        result = PatternResult()
        # Already checked by pre-increment; this checks if already ++i but not unchecked
        pattern = r'for\s*\([^;]*;\s*[^;]*;\s*(?:\+\+(\w+)|(\w+)\+\+)\s*\)'
        for m in re.finditer(pattern, file_content):
            var = m.group(1) or m.group(2)
            full = m.group(0)
            # Skip if already unchecked
            if 'unchecked' in full:
                continue
            line = self._line_number(file_content, m.start())
            result.findings.append(self._make_finding(
                line,
                full.strip()[:80],
                f"Loop increment `{var}` has Solidity's built-in overflow check. "
                f"Since loop counters are bounded, this is unnecessary overhead.",
                f"Use `unchecked {{ ++{var}; }}` in the for-loop update to save ~80 gas/iter.",
            ))
        return result


LOOP_PATTERNS = [
    CacheArrayLengthPattern(),
    PostIncrementPattern(),
    UncheckedIncrementPattern(),
]
