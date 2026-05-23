"""AI-powered deep analysis via MiMo API."""
from __future__ import annotations
import os
import httpx
from typing import List

from .patterns.base import Finding, Severity, Category

MIMO_API_BASE = os.environ.get("MIMO_API_BASE", "http://localhost:20128/v1")


def get_api_key() -> str | None:
    return os.environ.get("MIMO_API_KEY") or os.environ.get("ROUTER_API_KEY")


def ai_analyze_contract(file_content: str, existing_findings: List[Finding]) -> str | None:
    """Send contract to MiMo API for deeper analysis beyond pattern matching."""
    api_key = get_api_key()
    if not api_key:
        return None

    findings_summary = "\n".join(
        f"- Line {f.line}: {f.pattern_name} ({f.severity.value}) — {f.description}"
        for f in existing_findings[:20]  # Limit context
    ) if existing_findings else "No pattern-based findings."

    prompt = f"""You are a Solidity gas optimization expert. Analyze this contract for gas inefficiencies.

Known pattern-based findings:
{findings_summary}

Contract code:
```solidity
{file_content[:8000]}
```

Provide:
1. Additional gas issues not caught by pattern matching
2. Architecture-level optimizations
3. Specific gas savings estimates where possible
4. Priority ranking of optimizations

Format as a concise markdown report."""

    try:
        with httpx.Client(timeout=60) as client:
            resp = client.post(
                f"{MIMO_API_BASE}/chat/completions",
                headers={
                    "Authorization": f"Bearer {api_key}",
                    "Content-Type": "application/json",
                },
                json={
                    "model": "xmtp/mimo-v2.5-pro",
                    "messages": [
                        {"role": "system", "content": "You are a Solidity gas optimization expert."},
                        {"role": "user", "content": prompt},
                    ],
                    "max_tokens": 2000,
                    "temperature": 0.3,
                    "stream": False,
                },
            )
            resp.raise_for_status()
            # Handle SSE response from 9Router
            text = resp.text
            if text.startswith("data: "):
                # Parse SSE format
                import json
                lines = text.strip().split("\n")
                for line in lines:
                    if line.startswith("data: ") and line != "data: [DONE]":
                        data = json.loads(line[6:])
                        return data["choices"][0]["message"]["content"]
            else:
                # Regular JSON response
                data = resp.json()
                return data["choices"][0]["message"]["content"]
    except Exception as e:
        return f"AI analysis failed: {e}"
