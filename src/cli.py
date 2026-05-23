"""CLI entry point for GasOpt."""
from __future__ import annotations
from pathlib import Path

import click

from .scanner import scan_path
from .reporter import format_markdown, print_terminal
from .patterns.base import Severity
from .ai_analyzer import ai_analyze_contract, get_api_key
from .parser import parse_solidity


@click.group()
@click.version_option(version="0.1.0", prog_name="gasopt")
def main():
    """GasOpt — Solidity Gas Optimization Analyzer.

    Detects gas-inefficient patterns in Solidity smart contracts
    and suggests fixes with estimated savings.
    """
    pass


@main.command()
@click.argument("path", type=click.Path(exists=True))
@click.option("--recursive", "-r", is_flag=True, help="Scan directories recursively")
@click.option("--format", "-f", "fmt", type=click.Choice(["terminal", "markdown"]), default="terminal")
@click.option("--output", "-o", type=click.Path(), default=None, help="Output file path")
@click.option("--severity", "-s", type=str, default=None,
              help="Filter by severity: high,medium,low (comma-separated)")
@click.option("--ai", is_flag=True, help="Enable AI-powered deep analysis (requires MIMO_API_KEY or ROUTER_API_KEY)")
def scan(path, recursive, fmt, output, severity, ai):
    """Scan Solidity files for gas optimization opportunities."""
    target = Path(path)

    # Parse severity filter
    severity_filter = None
    if severity:
        severity_filter = set()
        for s in severity.split(","):
            s = s.strip().lower()
            try:
                severity_filter.add(Severity(s))
            except ValueError:
                click.echo(f"Unknown severity: {s}. Use: high, medium, low", err=True)
                return

    # Run scan
    click.echo(f"Scanning {target}...")
    report = scan_path(target, recursive=recursive, severity_filter=severity_filter)

    if not report.results:
        click.echo("No .sol files found.")
        return

    # AI analysis
    if ai:
        api_key = get_api_key()
        if not api_key:
            click.echo("Warning: MIMO_API_KEY or ROUTER_API_KEY not set. Skipping AI analysis.", err=True)
        else:
            click.echo("Running AI analysis...")
            for result in report.results:
                if result.findings:
                    sol_file = parse_solidity(Path(result.file_path))
                    ai_report = ai_analyze_contract(sol_file.content, result.findings)
                    if ai_report:
                        click.echo(f"\n--- AI Analysis: {result.file_path} ---")
                        click.echo(ai_report)

    # Output
    if fmt == "markdown":
        md = format_markdown(report)
        if output:
            Path(output).write_text(md, encoding="utf-8")
            click.echo(f"Report written to {output}")
        else:
            click.echo(md)
    else:
        print_terminal(report)


@main.command()
def patterns():
    """List all detected gas optimization patterns."""
    from .patterns import ALL_PATTERNS
    click.echo(f"GasOpt — {len(ALL_PATTERNS)} patterns available:\n")
    for p in ALL_PATTERNS:
        click.echo(f"  [{p.severity.value.upper():6s}] {p.category.value:10s} | {p.name:25s} | {p.estimated_savings}")
    click.echo()


if __name__ == "__main__":
    main()
