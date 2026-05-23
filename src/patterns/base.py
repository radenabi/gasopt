"""Base pattern class for gas optimization detection."""
from __future__ import annotations
from dataclasses import dataclass, field
from enum import Enum
from typing import List
import re


class Severity(Enum):
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"


class Category(Enum):
    STORAGE = "storage"
    MEMORY = "memory"
    LOOP = "loop"
    ERROR = "error"
    TYPE = "type"
    LOGIC = "logic"
    FUNCTION = "function"
    DATA = "data"
    EXTERNAL = "external"


@dataclass
class Finding:
    pattern_name: str
    category: Category
    severity: Severity
    line: int
    column: int
    code_snippet: str
    description: str
    suggestion: str
    estimated_savings: str
    gas_saved: int  # approximate gas units saved


@dataclass
class PatternResult:
    findings: List[Finding] = field(default_factory=list)


class BasePattern:
    """Base class for all gas optimization patterns."""

    name: str = "base"
    description: str = ""
    category: Category = Category.STORAGE
    severity: Severity = Severity.MEDIUM
    estimated_savings: str = ""
    gas_saved: int = 0

    def check(self, lines: List[str], file_content: str) -> PatternResult:
        """Check for this pattern in the given Solidity code."""
        raise NotImplementedError

    def _make_finding(self, line: int, snippet: str, desc: str, suggestion: str) -> Finding:
        col = 0
        return Finding(
            pattern_name=self.name,
            category=self.category,
            severity=self.severity,
            line=line,
            column=col,
            code_snippet=snippet,
            description=desc,
            suggestion=suggestion,
            estimated_savings=self.estimated_savings,
            gas_saved=self.gas_saved,
        )

    @staticmethod
    def _find_matches(pattern: str, text: str) -> list[re.Match]:
        return list(re.finditer(pattern, text, re.MULTILINE))

    @staticmethod
    def _line_number(text: str, pos: int) -> int:
        return text[:pos].count('\n') + 1

    @staticmethod
    def _get_line(lines: list[str], line_num: int, context: int = 0) -> str:
        start = max(0, line_num - 1 - context)
        end = min(len(lines), line_num + context)
        return "\n".join(lines[start:end])
