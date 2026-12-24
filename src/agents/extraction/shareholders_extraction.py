"""LLM extraction for BRD mục 2 — cổ đông, thành viên góp vốn.

Members with their stake, capital and acquisition date and method, transfers,
relationships between owners, and — from the site visit / RBO — notes on who the
real owner is. Ownership percentages are read as printed, never derived by the
model; legal_checks.py derives them from capital ÷ charter only when absent.

Amounts are read exactly as printed plus ``source_unit`` and scaled to đồng in
``normalize_amounts`` — the only place a figure is converted.
"""

import re
from typing import Any

from src.agents.calculator.legal_checks import parse_pct
from src.agents.extraction.structured_extraction import (
    build_extraction_chain,
    run_extraction,
    scale_listed_amounts,
)
from src.prompts import system_prompt


REQUIRED_TOP_LEVEL_KEYS = {"members"}

_AMOUNT_FIELDS: dict[str | None, tuple[str, ...]] = {None: ("charter_capital",), "members": ("capital_amount",), "transfers": ("capital_amount",)}


def normalize_amounts(result: dict[str, Any]) -> dict[str, Any]:
    """Convert every amount to đồng using the result's source_unit, in place.

    [24/12] The ratio becomes a plain number ("83,500" → 83.5), so the logs, the calculators and the
    report-writing LLM all see the same percentage.
    """

    scale_listed_amounts(result, _AMOUNT_FIELDS)
    for key in ("members", "transfers"):
        for row in result.get(key) or []:
            if isinstance(row, dict) and "ownership_pct" in row:
                row["ownership_pct"] = parse_pct(row["ownership_pct"])
    return result


def fix_pct_comma(answer: Any) -> Any:
    """[24/12] ``"ownership_pct": 83,500`` without quotes is not valid JSON and lost the whole member list."""

    content = getattr(answer, "content", answer)
    if isinstance(content, list):                       # answer split into blocks
        content = "".join(b if isinstance(b, str) else b.get("text") or "" for b in content)
    fixed = re.sub(r'("ownership_pct"\s*:\s*)(\d+),(\d+)\s*%?', r"\1\2.\3", str(content))
    return answer if fixed == content else fixed


def build_shareholders_extraction_chain(llm: Any):
    """Build the JSON-output extraction chain for BRD mục 2 — cổ đông, thành viên góp vốn."""

    return build_extraction_chain(system_prompt("shareholders_extraction"), llm, fix_pct_comma)


def extract_shareholders_structured_data(
    chain: Any,
    filename: str,
    content: str,
    path: str = "",
) -> tuple[dict[str, Any] | None, str]:
    """Run the extraction chain and validate its shape. Never raises."""

    return run_extraction(
        chain,
        filename,
        content,
        REQUIRED_TOP_LEVEL_KEYS,
        "No shareholders_extraction_llm configured.",
        normalize_amounts,
    )
