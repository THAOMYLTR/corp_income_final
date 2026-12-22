"""[BRD 27/10] Bảng ngành tại TCB (PL1): (phân khúc, ngành) → ROS ngành, tăng trưởng ngành.

The table is src/templates/bang-nganh-tcb.csv (lines starting with "#" are notes): four
segments — SME, USME, MM, LC — with the same 110 industries and their own ROS / growth.
Used twice: the business_model prompt lists the industry names (with their sector, since
"Khác" exists in several sectors) so the LLM picks one, and the business-plan projection
(mục 5) reads ROS / growth of that industry in the company's segment.

Segment = by revenue of the latest year: MSME < 80 tỷ, SME < 200 tỷ, USME < 600 tỷ,
MM < 2000 tỷ, LC ≥ 2000 tỷ (financial_metrics.segment_code). [05/11] MSME has 30 industries
of its own; an industry missing there uses its SME row.
"""

from __future__ import annotations

import csv
from functools import lru_cache
from typing import Any

from src.utils.common import normalize_text
from src.utils.paths import PROJECT_ROOT

INDUSTRY_FILE = PROJECT_ROOT / "src" / "templates" / "bang-nganh-tcb.csv"
DEFAULT_SEGMENT = "SME"          # segment unknown (no revenue) → SME rows


def _number(text: str) -> float | None:
    try:
        return float(str(text).strip().replace(",", "."))
    except ValueError:
        return None


@lru_cache(maxsize=1)
def industries() -> tuple[dict[str, Any], ...]:
    """Every row: {segment, sector, sub_segment, bizline, name, ros, growth}."""

    if not INDUSTRY_FILE.is_file():
        return ()
    lines = [line for line in INDUSTRY_FILE.read_text(encoding="utf-8").splitlines()
             if line.strip() and not line.startswith("#")]
    return tuple({
        "segment": row.get("Phân khúc", ""),
        "sector": row.get("Lĩnh vực kinh tế", ""),
        "sub_segment": row.get("Sub-segment_ENG", ""),
        "bizline": row.get("Bizline - Sub-segment", ""),
        "name": row.get("Ngành", ""),
        "ros": _number(row.get("ROS", "")),
        "growth": _number(row.get("Tăng trưởng ngành", "")),
        # [05/11] loại hình → bang-phan-bo-nganh.csv (tỷ trọng thông thường của TSNH)
        "business_group": row.get("Loại hình doanh nghiệp", ""),
    } for row in csv.DictReader(lines))


ALLOCATION_FILE = PROJECT_ROOT / "src" / "templates" / "bang-phan-bo-nganh.csv"
# [05/11] columns of bang-phan-bo-nganh.csv → financial field of the balance sheet
ALLOCATION_ITEMS = (("Tiền", "cash"), ("ĐTTC NH", "short_term_investments"),
                    ("Phải thu NH", "receivables"), ("HTK", "inventory"))


@lru_cache(maxsize=1)
def allocations() -> tuple[dict[str, Any], ...]:
    """[05/11] Bảng phân bổ ngành nghề: {group, ranges: {field: (min, max)}, note} per loại hình."""

    if not ALLOCATION_FILE.is_file():
        return ()
    lines = [line for line in ALLOCATION_FILE.read_text(encoding="utf-8").splitlines()
             if line.strip() and not line.startswith("#")]
    return tuple({
        "group": row["Loại hình doanh nghiệp"],
        "ranges": {field: (_number(row[f"{label} min"]), _number(row[f"{label} max"]))
                   for label, field in ALLOCATION_ITEMS},
        "note": row.get("Đặc thù", ""),
    } for row in csv.DictReader(lines))


def allocation(group: Any) -> dict[str, Any] | None:
    """[05/11] The allocation row of a loại hình (accents, case and spaces ignored); None if none."""

    key = normalize_text(str(group or "")).replace(" ", "")
    return next((row for row in allocations() if normalize_text(row["group"]).replace(" ", "") == key), None) \
        if key else None


def prompt_list() -> str:
    """One "Ngành — Lĩnh vực" per line (each industry once), for the business_model prompt."""

    seen, lines = set(), []
    for row in industries():
        key = (row["name"], row["sector"])
        if key not in seen:
            seen.add(key)
            lines.append(f"- {row['name']} — {row['sector']}")
    return "\n".join(lines) or "(chưa có bảng ngành TCB)"


# [08/12] Loại hình from the TCB industry row, read off the start of Sub-segment_ENG
# (Manufacturing… / Trading… / Services… / …Construction…). Developers, financial
# intermediation and "Others" do not say → "" (the report then asks the user).
BUSINESS_TYPE_LABELS = {"san_xuat": "sản xuất", "thuong_mai": "thương mại",
                        "dich_vu_xay_lap": "dịch vụ xây lắp", "dich_vu_khac": "dịch vụ khác"}


def business_type_of(row: dict[str, Any] | None) -> str:
    """san_xuat | thuong_mai | dich_vu_xay_lap | dich_vu_khac | '' for one industry row."""

    words = normalize_text(str((row or {}).get("sub_segment") or "")).split()
    if not words:
        return ""
    if words[0] == "manufacturing":
        return "san_xuat"
    if words[0] == "trading":
        return "thuong_mai"
    if "construction" in words:
        return "dich_vu_xay_lap"
    if words[0] in ("services", "service", "accommodation"):
        return "dich_vu_khac"
    name = normalize_text(str((row or {}).get("name") or ""))      # "Others" in English: try the Vietnamese name
    for prefix, kind in (("san xuat", "san_xuat"), ("thuong mai", "thuong_mai"),
                         ("xay dung", "dich_vu_xay_lap"), ("dich vu", "dich_vu_khac")):
        if name.startswith(prefix):
            return kind
    return ""


def lookup(name: Any, segment: str = "", sector: Any = "") -> dict[str, Any] | None:
    """The row of ``name`` (Ngành, Sub-segment_ENG or Bizline; accents and case ignored)
    in ``segment``; ``sector`` breaks ties ("Khác" exists in every sector)."""

    key = normalize_text(str(name or ""))
    if not key:
        return None
    segment = segment or DEFAULT_SEGMENT
    found = [row for row in industries()
             if key in (normalize_text(row["name"]), normalize_text(row["sub_segment"]),
                        normalize_text(row["bizline"]))]
    # [Guidance 05/11] MSME (< 80 tỷ) has no rows of its own in the table yet → SME rows
    in_segment = ([row for row in found if row["segment"] == segment]
                  or [row for row in found if segment == "MSME" and row["segment"] == "SME"] or found)
    wanted = normalize_text(str(sector or ""))
    return next((row for row in in_segment if wanted and normalize_text(row["sector"]) == wanted),
                in_segment[0] if in_segment else None)
