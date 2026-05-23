"""Solidity file parser."""
from __future__ import annotations
from pathlib import Path
from dataclasses import dataclass


@dataclass
class SolidityFile:
    path: Path
    content: str
    lines: list[str]
    pragma: str | None = None
    contract_name: str | None = None


def parse_solidity(path: Path) -> SolidityFile:
    """Parse a .sol file into a SolidityFile object."""
    content = path.read_text(encoding="utf-8")
    lines = content.splitlines()

    # Extract pragma
    pragma = None
    for line in lines:
        stripped = line.strip()
        if stripped.startswith("pragma solidity"):
            pragma = stripped.rstrip(";")
            break

    # Extract contract name
    contract_name = None
    import re
    m = re.search(r'(?:contract|library|interface)\s+(\w+)', content)
    if m:
        contract_name = m.group(1)

    return SolidityFile(
        path=path,
        content=content,
        lines=lines,
        pragma=pragma,
        contract_name=contract_name,
    )


def find_solidity_files(path: Path, recursive: bool = False) -> list[Path]:
    """Find all .sol files in a directory."""
    if path.is_file() and path.suffix == ".sol":
        return [path]
    if path.is_dir():
        if recursive:
            return sorted(path.rglob("*.sol"))
        return sorted(path.glob("*.sol"))
    return []
