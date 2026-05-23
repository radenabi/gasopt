"""Error handling optimization patterns."""
from __future__ import annotations
from typing import List
import re
from .base import BasePattern, PatternResult, Category, Severity


class RequireStringPattern(BasePattern):
    """Detect require() with string messages — custom errors are cheaper."""
    name = "require-string"
    description = "require() with string message — custom errors save ~50 gas per revert"
    category = Category.ERROR
    severity = Severity.MEDIUM
    estimated_savings = "~50 gas per revert + deployment savings"
    gas_saved = 50

    def check(self, lines: List[str], file_content: str) -> PatternResult:
        result = PatternResult()
        # Match require(condition, "string message")
        pattern = r'require\s*\([^,]+,\s*"([^"]+)"\s*\)'
        for m in re.finditer(pattern, file_content):
            msg = m.group(1)
            line = self._line_number(file_content, m.start())
            # Suggest error name from message
            error_name = ''.join(word.capitalize() for word in msg.split()[:3]).replace('-', '').replace('_', '')
            error_name = re.sub(r'[^a-zA-Z0-9]', '', error_name)
            result.findings.append(self._make_finding(
                line,
                m.group(0).strip()[:80],
                f'require(..., "{msg}") uses a string literal. String storage in bytecode '
                f"costs deployment gas and runtime comparison costs ~50 gas more than error selector.",
                f"Replace with custom error: `error {error_name}();` then "
                f"`if (!condition) revert {error_name}();`",
            ))
        return result


ERROR_PATTERNS = [
    RequireStringPattern(),
]
