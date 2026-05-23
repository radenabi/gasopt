"""Storage optimization patterns."""
from __future__ import annotations
from typing import List
import re
from .base import BasePattern, PatternResult, Category, Severity


class RedundantSloadPattern(BasePattern):
    """Detect repeated storage reads that should be cached in memory."""
    name = "redundant-sload"
    description = "Multiple reads of the same storage variable — cache in memory to save ~2100 gas per extra SLOAD"
    category = Category.STORAGE
    severity = Severity.HIGH
    estimated_savings = "~2100 gas per cached SLOAD"
    gas_saved = 2100

    def check(self, lines: List[str], file_content: str) -> PatternResult:
        result = PatternResult()
        # Find storage variable declarations
        storage_vars = re.findall(
            r'uint\d*\s+(?:public\s+|private\s+|internal\s+)?(\w+)\s*[;=]',
            file_content,
        )
        storage_vars += re.findall(
            r'address\s+(?:public\s+|private\s+|internal\s+)?(\w+)\s*[;=]',
            file_content,
        )
        storage_vars += re.findall(
            r'bool\s+(?:public\s+|private\s+|internal\s+)?(\w+)\s*[;=]',
            file_content,
        )
        storage_vars += re.findall(
            r'mapping\s*\([^)]+\)\s+(?:public\s+|private\s+|internal\s+)?(\w+)\s*[;=]',
            file_content,
        )

        # For each function, check if same storage var is read 2+ times
        fn_blocks = re.finditer(
            r'function\s+\w+\s*\([^)]*\)[^{]*\{(.*?)(?=\n\s{0,4}\}|\nfunction|\Z)',
            file_content,
            re.DOTALL,
        )
        for fn_match in fn_blocks:
            fn_body = fn_match.group(1)
            fn_start = file_content[:fn_match.start()].count('\n') + 1
            for var in storage_vars:
                # Count reads (exclude writes: var = ..., var +=, etc.)
                reads = re.findall(
                    rf'\b{var}\b(?!\s*(?:=|\+\=|-\=|\*\=|/\=|\|=|\&=|\^=|<<=|>>=))',
                    fn_body,
                )
                if len(reads) >= 2:
                    line = fn_start + fn_body.split(var)[0].count('\n')
                    result.findings.append(self._make_finding(
                        line,
                        f"Variable '{var}' read {len(reads)} times in function",
                        f"Storage variable '{var}' is read {len(reads)} times without caching. "
                        f"Each SLOAD after the first costs ~2100 gas (warm access ~100 gas in post-EIP-2929).",
                        f"Cache '{var}' in a local variable: `uint256 _{var} = {var};` then use `_{var}` throughout.",
                    ))
        return result


class StructPackingPattern(BasePattern):
    """Detect structs that could be packed into fewer storage slots."""
    name = "struct-packing"
    description = "Struct fields not packed optimally — reorder to minimize storage slots (~2000 gas/slot)"
    category = Category.STORAGE
    severity = Severity.MEDIUM
    estimated_savings = "~2000 gas per saved slot"
    gas_saved = 2000

    def check(self, lines: List[str], file_content: str) -> PatternResult:
        result = PatternResult()
        struct_blocks = re.finditer(
            r'struct\s+(\w+)\s*\{(.*?)\}',
            file_content,
            re.DOTALL,
        )
        for struct_match in struct_blocks:
            struct_name = struct_match.group(1)
            body = struct_match.group(2)
            fields = re.findall(
                r'\s*(uint\d*|int\d*|address|bool|bytes\d*)\s+(\w+)\s*;',
                body,
            )
            if len(fields) < 2:
                continue

            slot_size = 0
            needs_repack = False
            for ftype, fname in fields:
                size = self._type_size(ftype)
                if slot_size + size > 32 and slot_size < 32:
                    needs_repack = True
                if slot_size + size > 32:
                    slot_size = size
                else:
                    slot_size += size

            if needs_repack:
                line = file_content[:struct_match.start()].count('\n') + 1
                result.findings.append(self._make_finding(
                    line,
                    f"struct {struct_name} {{ ... }}",
                    f"Struct '{struct_name}' fields may not be packed optimally. "
                    f"Variables smaller than 32 bytes can share a slot.",
                    f"Reorder fields in '{struct_name}': group types that sum to <=32 bytes together "
                    f"(e.g., address(20) + bool(1) + uint96(12) = 33 bytes — fits in 2 slots).",
                ))
        return result

    @staticmethod
    def _type_size(t: str) -> int:
        if t == "address":
            return 20
        if t == "bool":
            return 1
        if t.startswith("bytes"):
            return int(t[5:]) if len(t) > 5 else 32
        if t.startswith("uint"):
            bits = int(t[4:]) if len(t) > 4 else 256
            return bits // 8
        if t.startswith("int"):
            bits = int(t[3:]) if len(t) > 3 else 256
            return bits // 8
        return 32


class ImmutableConstantPattern(BasePattern):
    """Detect state variables that could be immutable or constant."""
    name = "immutable-constant"
    description = "State variable set once — use immutable/constant to save ~2100 gas per read"
    category = Category.STORAGE
    severity = Severity.MEDIUM
    estimated_savings = "~2100 gas per read"
    gas_saved = 2100

    def check(self, lines: List[str], file_content: str) -> PatternResult:
        result = PatternResult()
        # Find state variables that are NOT immutable/constant
        state_vars = re.finditer(
            r'^\s+(uint\d*|int\d*|address|bool|bytes\d*)\s+(?:public\s+|private\s+|internal\s+)?(\w+)\s*;',
            file_content,
            re.MULTILINE,
        )
        for m in state_vars:
            ftype, vname = m.group(1), m.group(2)
            # Check if variable is written (assigned) in constructor only
            # Simple heuristic: check if appears in constructor
            constructor_match = re.search(
                r'constructor\s*\([^)]*\)\s*\{(.*?)\}',
                file_content,
                re.DOTALL,
            )
            if not constructor_match:
                continue
            ctor_body = constructor_match.group(1)
            # Check if assigned in constructor
            if re.search(rf'\b{vname}\s*=', ctor_body):
                # Check if NOT assigned elsewhere (outside constructor)
                rest = file_content[:constructor_match.start()] + file_content[constructor_match.end():]
                # Remove function signatures (read-only)
                rest_no_fns = re.sub(r'function\s+\w+\s*\([^)]*\)[^{]*\{[^}]*\}', '', rest, flags=re.DOTALL)
                if not re.search(rf'\b{vname}\s*=', rest_no_fns):
                    line = file_content[:m.start()].count('\n') + 1
                    result.findings.append(self._make_finding(
                        line,
                        m.group(0).strip(),
                        f"Variable '{vname}' is only set in constructor. "
                        f"Reading from storage costs ~2100 gas; immutable reads cost ~3 gas.",
                        f"Declare as `immutable`: `{ftype} immutable {vname};`",
                    ))
        return result


class ZeroToStoragePattern(BasePattern):
    """Detect writes that change storage from zero to non-zero (most expensive)."""
    name = "zero-to-storage"
    description = "Writing to storage that was zero costs ~20000 gas — consider pre-warming or alternative patterns"
    category = Category.STORAGE
    severity = Severity.LOW
    estimated_savings = "~20000 gas per cold slot"
    gas_saved = 20000

    def check(self, lines: List[str], file_content: str) -> PatternResult:
        result = PatternResult()
        # Look for mapping writes that could be first-write
        mapping_writes = re.finditer(
            r'(\w+)\[(\w+)\]\s*=\s*',
            file_content,
        )
        for m in mapping_writes:
            var_name = m.group(1)
            line = self._line_number(file_content, m.start())
            result.findings.append(self._make_finding(
                line,
                m.group(0).strip(),
                f"First write to mapping '{var_name}[key]' from zero costs ~20000 gas (cold SSTORE).",
                f"Consider if this slot can be pre-warmed, or use a pattern where the slot "
                f"already has a non-zero value (e.g., initialize with sentinel value).",
            ))
        return result


STORAGE_PATTERNS = [
    RedundantSloadPattern(),
    StructPackingPattern(),
    ImmutableConstantPattern(),
    ZeroToStoragePattern(),
]
