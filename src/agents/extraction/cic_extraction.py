"""[BRD 16/10] LLM extraction of the CIC reports S10A / R20 — Phụ lục 01 mục 4.

The LLM copies each printed line; src/agents/calculator/cic_metrics.py sums the
lines per bank, checks the report date and decides the bureau group.
"""

from typing import Any

from src.agents.extraction.structured_extraction import (
    build_extraction_chain,
    resolve_money_multiplier,
    run_extraction,
    scale_amount,
)
from src.prompts import system_prompt

REQUIRED_TOP_LEVEL_KEYS = {"report_type", "lenders"}
_LENDER_FIELDS = ("short_term", "long_term", "finance_lease", "other", "off_balance")


# [10/12] Dư nợ USD quy đổi: số USD × 26.000 VND (báo cáo hiển thị ÷ 10^6 → triệu đồng).
USD_VND_RATE = 26_000


def _is_usd(row: dict[str, Any]) -> bool:
    return str(row.get("currency") or "").strip().upper() in ("USD", "US$", "$")


def normalize_amounts(result: dict[str, Any]) -> dict[str, Any]:
    multiplier = resolve_money_multiplier(result.get("source_unit"))
    # [10/12] USD lines: amounts as printed in USD → đồng at USD_VND_RATE (not the VND unit).
    usd_lines = [r for r in result.get("lenders") or [] if isinstance(r, dict) and _is_usd(r)]
    for row in usd_lines:
        for field in _LENDER_FIELDS:
            value = row.get(field)
            row[field] = value * USD_VND_RATE if isinstance(value, (int, float)) and not isinstance(value, bool) else None
        row["currency"] = "USD→VND"
    for month in result.get("monthly_balances_12m") or []:
        if isinstance(month, dict):
            usd = month.pop("balance_usd", None)
            month["_usd_dong"] = usd * USD_VND_RATE if isinstance(usd, (int, float)) and not isinstance(usd, bool) else 0
    result["usd_converted"] = bool(usd_lines) or any(
        isinstance(m, dict) and m.get("_usd_dong") for m in result.get("monthly_balances_12m") or [])
    for key, fields in (("lenders", _LENDER_FIELDS), ("collaterals", ("value",)),
                        ("special_mention_12m", ("amount",)), ("bad_debt_5y", ("amount",)),
                        ("card_late_payment_3y", ("amount",)),  # [BRD 27/10]
                        ("monthly_balances_12m", ("balance",))):
        rows = [r for r in result.get(key) or [] if isinstance(r, dict)]
        for row in rows:
            if key == "lenders" and row.get("currency") == "USD→VND":
                continue                                      # already in đồng
            for field in fields:
                row[field] = scale_amount(row.get(field), multiplier)
            if key == "monthly_balances_12m":
                usd = row.pop("_usd_dong", 0) or 0
                if usd:
                    row["balance"] = (row.get("balance") or 0) + usd
        result[key] = rows
    result["source_unit"] = "dong"
    return result


def build_cic_extraction_chain(llm: Any):
    return build_extraction_chain(system_prompt("cic_extraction"), llm)


def extract_cic_structured_data(chain: Any, filename: str, content: str, path: str = ""):
    return run_extraction(chain, filename, content, REQUIRED_TOP_LEVEL_KEYS,
                          "No cic_extraction_llm configured.", normalize_amounts)
