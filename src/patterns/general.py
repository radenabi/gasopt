"""General gas optimization patterns."""
from __future__ import annotations
from typing import List
import re
from .base import BasePattern, PatternResult, Category, Severity


class ShortCircuitPattern(BasePattern):
    """Detect AND/OR conditions that could benefit from short-circuit ordering."""
    name = "short-circuit"
    description = "Boolean conditions may benefit from reordering for short-circuit evaluation"
    category = Category.LOGIC
    severity = Severity.LOW
    estimated_savings = "~10-100 gas per evaluation"
    gas_saved = 50

    def check(self, lines: List[str], file_content: str) -> PatternResult:
        result = PatternResult()
        # Detect: cheap_check && expensive_check (could be reordered)
        # Heuristic: external call in second position of &&
        pattern = r'(\w+\.\w+\([^)]*\))\s*&&\s*(\w+(?:\.\w+)?)\b'
        for m in re.finditer(pattern, file_content):
            left, right = m.group(1), m.group(2)
            line = self._line_number(file_content, m.start())
            result.findings.append(self._make_finding(
                line,
                m.group(0).strip()[:80],
                f"Condition has external/function call '{left}' before simple check '{right}'. "
                f"If the second condition is cheaper, reorder for short-circuit savings.",
                f"Put the cheaper/more-likely-to-fail condition first: "
                f"`{right} && {left}` to leverage short-circuit evaluation.",
            ))
        return result


class GreaterThanZeroPattern(BasePattern):
    """Detect > 0 comparisons — != 0 is cheaper."""
    name = "gt-zero"
    description = "Using > 0 instead of != 0 — saves ~3 gas per comparison"
    category = Category.LOGIC
    severity = Severity.LOW
    estimated_savings = "~3 gas per comparison"
    gas_saved = 3

    def check(self, lines: List[str], file_content: str) -> PatternResult:
        result = PatternResult()
        pattern = r'\b(\w+)\s*>\s*0\b'
        for m in re.finditer(pattern, file_content):
            var = m.group(1)
            # Skip if it's a literal or type
            if var in ('uint', 'int', 'uint256', 'int256'):
                continue
            line = self._line_number(file_content, m.start())
            result.findings.append(self._make_finding(
                line,
                m.group(0).strip(),
                f"`{var} > 0` compiles to GT + ISZERO. `{var} != 0` compiles to ISZERO only, "
                f"saving ~3 gas.",
                f"Replace `{var} > 0` with `{var} != 0`.",
            ))
        return result


GENERAL_PATTERNS = [
    ShortCircuitPattern(),
    GreaterThanZeroPattern(),
]
