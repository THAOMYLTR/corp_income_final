"""[01/12] Độ phủ (coverage) của báo cáo so với thông tin đã OCR — chỉ số cho bảng assessment scoring.

    Độ phủ = số thông tin ĐẠT / số thông tin template cần VÀ có trong hồ sơ        (ngưỡng 95%)

- Mẫu số: danh mục thông tin của template Phụ lục 01 (``CATALOGUE`` bên dưới) mà hồ sơ CÓ (đọc từ các
  file ``*_extraction.json`` / ``corp_income.json`` của lần chạy). Hồ sơ không có (vd không có CIC, không
  có PAKD) → không tính vào mẫu số.
- Một thông tin ĐẠT khi: có trên báo cáo (ô không trống / không "Chưa có thông tin") VÀ đúng với nguồn
  (tên / số có trong chữ OCR, hoặc bằng giá trị đã trích xuất). Không kiểm tra được độ đúng (vd số do
  code tự suy theo TT133) → chỉ cần có trên báo cáo, ghi chú lại.
- Mỗi dòng ghi rõ: có trong hồ sơ / có trên báo cáo / đúng nguồn / điểm (1 hoặc 0) — chấm lại bằng tay được.

Thêm / bớt thông tin cần phủ: sửa các hàm ``_section_*`` (mỗi mục template một hàm).
"""

from __future__ import annotations

import base64
import re
from typing import Any

from src.agents.calculator.legal_checks import parse_pct
from src.eval.post_run import (TOL_MILLION, _files_with, _fig, _ocr_numbers, _plain, _printed_forms,
                               UNITS, md_kv, md_rows, md_table_rows, section, vn_number)

COVERAGE_TARGET = 0.95
EMPTY_MARKS = ("Chưa có thông tin", "Không có thông tin", "Đề nghị người dùng")
SECTIONS = ("1. Pháp lý", "2. Hoạt động kinh doanh", "3. Tài chính", "4. Dư nợ TCTD", "5. Kết luận")


def _item(sec: str, info: str, available: bool, shown: bool, correct: bool | None, note: str = "") -> dict:
    score = 1 if available and shown and correct is not False else 0
    return {"muc": sec, "thong_tin": info, "co_trong_ho_so": "Có" if available else "Không",
            "co_tren_bao_cao": "Có" if shown else "Không",
            "dung_nguon": {True: "Đúng", False: "Sai", None: "—"}[correct],
            "diem": score if available else "", "ghi_chu": note}


def _filled(value: str) -> bool:
    value = re.sub(r"<[^>]+>", " ", value or "").strip()
    return bool(value) and value not in ("—", "-") and not any(m in value for m in EMPTY_MARKS)


def _values(ext: dict, key: str) -> list:
    """Mọi giá trị khác rỗng của ``key`` trong một file *_extraction.json ({file: dữ liệu})."""

    return [d.get(key) for d in ext.values() if isinstance(d, dict) and d.get(key) not in (None, "", [], {})]


def _names(value: Any) -> list[str]:
    items = value if isinstance(value, list) else [value]
    return [str(i.get("name") if isinstance(i, dict) else i).strip() for i in items
            if (i.get("name") if isinstance(i, dict) else i)]


# --------------------------------------------------------------------------- #
# 1. Pháp lý
# --------------------------------------------------------------------------- #
def _section_legal(run: dict, ext: dict) -> list[dict]:
    S, out, kv = SECTIONS[0], [], md_kv(run["md"])
    legal, members, reps = ext.get("legal_basic", {}), ext.get("shareholders", {}), ext.get("legal_rep", {})
    for info, key, label in (("Tên doanh nghiệp", "company_name", "Tên doanh nghiệp"),
                             ("Mã số thuế", "tax_code", "Mã số thuế")):
        shown = kv.get(label, "")
        correct = None
        if _filled(shown):
            needle = re.sub(r"\D", "", shown) if key == "tax_code" else shown
            pattern = r"[\s.\-]?".join(needle) if key == "tax_code" else None
            correct = (any(re.search(pattern, t) for t in run["ocr"].values()) if pattern
                       else bool(_files_with(run, needle)))
        out.append(_item(S, info, bool(_values(legal, key)), _filled(shown), correct))
    founded = _values(legal, "establishment_date")
    shown = kv.get("Năm thành lập", "")
    years = {m for d in founded for m in re.findall(r"\d{4}", str(d))}
    out.append(_item(S, "Năm thành lập / ngày đăng ký lần đầu", bool(founded), _filled(shown),
                     any(y in shown for y in years) if _filled(shown) and years else None))
    rep_names = {n for v in _values(legal, "legal_representatives") + _values(reps, "legal_representatives")
                 for n in _names(v)}
    shown = kv.get("Người đại diện theo PL", "")
    out.append(_item(S, "Người đại diện theo PL", bool(rep_names), _filled(shown),
                     bool(_files_with(run, shown.split(",")[0])) if _filled(shown) else None))
    shown = kv.get("Tình trạng hoạt động", "")
    out.append(_item(S, "Tình trạng hoạt động (tra cứu)", bool(_values(legal, "operating_status")), _filled(shown),
                     None))
    # 1b — mỗi thành viên góp vốn / người trong ban lãnh đạo + tỷ lệ góp vốn
    table = {_plain(r[0].replace("(*)", "")): r for r in md_table_rows(run["md"], "Tên thành viên góp vốn")}
    seen: dict[str, float | None] = {}
    for data in members.values():
        if not isinstance(data, dict):
            continue
        for m in data.get("members") or []:
            name = str(m.get("name") or "").strip()
            if name and (_plain(name) not in seen or seen[_plain(name)] is None):
                seen[_plain(name)] = parse_pct(m.get("ownership_pct"))   # [24/12] "83,000" = 83%
                seen.setdefault("_label_" + _plain(name), name)
        for p in data.get("people") or []:
            if p.get("name"):
                seen.setdefault(_plain(p["name"]), None)
                seen.setdefault("_label_" + _plain(p["name"]), p["name"])
    for key, pct in seen.items():
        if key.startswith("_label_"):
            continue
        name, row = seen["_label_" + key], table.get(key)
        out.append(_item(S, f"1b Thành viên / ban lãnh đạo: {name}", True, row is not None,
                         bool(_files_with(run, name)) if row else None))
        if pct is not None:
            shown_pct = vn_number(row[1]) if row and len(row) > 1 else None
            out.append(_item(S, f"1b Tỷ lệ góp vốn: {name}", True, shown_pct is not None,
                             abs(shown_pct - float(pct)) < 0.01 if shown_pct is not None else None,
                             f"hồ sơ {pct:g}%"))
    return out


# --------------------------------------------------------------------------- #
# 2. Hoạt động kinh doanh
# --------------------------------------------------------------------------- #
def _svg_text(md: str) -> str:
    texts = []
    for blob in re.findall(r"data:image/svg\+xml;base64,([A-Za-z0-9+/=]+)", md):
        svg = base64.b64decode(blob).decode("utf-8", errors="replace")
        texts += re.findall(r"<text[^>]*>(.*?)</text>", svg, flags=re.S)
    return _plain(" ".join(texts))


def _section_business(run: dict, ext: dict) -> list[dict]:
    S, out, kv, corp = SECTIONS[1], [], md_kv(run["md"]), run["corp"]
    bm, legal = ext.get("business_model", {}), ext.get("legal_basic", {})
    site = any("thuc_dia" in str(d.get("document_type", "")) for d in corp.get("documents") or [])
    has_product = bool(_values(bm, "product_service") or _values(bm, "industry") or site)
    out.append(_item(S, "Sản phẩm / dịch vụ (loại hình, ngành, diễn giải)", has_product,
                     _filled(kv.get("Sản phẩm/ dịch vụ", "")), None))
    address = kv.get("Địa chỉ", "")
    tsc = re.search(r"TSC:\s*(.*?)(?:<br>|$)", address)
    tsc_text = re.sub(r"\(.*?\)", "", tsc.group(1)).strip() if tsc else ""
    ocr_words = set(_plain(" ".join(run["ocr"].values())).split())
    words = [w for w in _plain(tsc_text).split() if len(w) > 1]
    out.append(_item(S, "Địa chỉ trụ sở chính", bool(_values(legal, "head_office_address")) or site,
                     _filled(tsc_text), (sum(w in ocr_words for w in words) / len(words) >= 0.6) if words and _filled(tsc_text) else None,
                     "đúng = ≥ 60% từ của địa chỉ có trong OCR"))
    model = corp.get("business_model") or {}
    drawn = _svg_text(run["md"])
    for side, label in (("suppliers", "Đối tác đầu vào"), ("customers", "Đối tác đầu ra")):
        for p in model.get(side) or []:
            key = _plain(p.get("name", ""))[:20]                      # the diagram wraps / cuts long names
            out.append(_item(S, f"2b {label}: {p.get('name')}", True, bool(key) and key in drawn,
                             bool(_files_with(run, p.get("name", ""))) if key in drawn else None))
    return out


# --------------------------------------------------------------------------- #
# 3. Tài chính
# --------------------------------------------------------------------------- #
def _number_in_ocr(run: dict, year: str, field: str) -> bool | None:
    fig = run["corp"]["financials"]["years"].get(year) or {}
    if field in (fig.get("_derived") or []):
        return None
    text = run["ocr"].get((fig.get("_source") or {}).get(field, ""))
    if text is None:
        return None
    numbers = _ocr_numbers(text)
    return any(_printed_forms(fig[field] / m) & numbers for m in UNITS.values())


def _section_financial(run: dict, ext: dict) -> list[dict]:
    S, out, corp, md = SECTIONS[2], [], run["corp"], run["md"]
    fin = corp.get("financials") or {}
    years = sorted(fin.get("years") or {})[-2:]                        # template: N-2, N-1
    if not years:
        return out
    out.append(_item(S, "Nguồn BCTC", True, _filled(md_kv(md).get("Nguồn", "")), None))
    tables = []
    for header_with in ("% Tỷ trọng", "Tăng/giảm"):
        header, rows = md_rows(md, header_with)
        tables.append(({r[0]: r for r in rows}, [h for h in header if re.fullmatch(r"\d{4}", h)], header_with))
    wanted = (("Tổng tài sản", "total_assets", 0), ("Doanh thu thuần", "net_revenue", 1), ("LNST", "profit_after_tax", 1))
    for label, field, t in wanted:
        rows, shown_years, kind = tables[t]
        for year in years:
            value = _fig(run, year, field)
            if value is None:
                continue
            row = rows.get(label)
            cell = None
            if row and year in shown_years:
                i = shown_years.index(year)
                cell = vn_number(row[1 + (2 * i if kind == "% Tỷ trọng" else i)])
            ok = cell is not None and abs(cell - value / 1e6) <= TOL_MILLION
            out.append(_item(S, f"{label} {year}", True, cell is not None,
                             (_number_in_ocr(run, year, field) if ok else False) if cell is not None else None))
    rows, shown_years, _ = tables[0]
    for year in years:
        ca, cl = _fig(run, year, "current_assets"), _fig(run, year, "current_liabilities")
        if ca is None or not cl:
            continue
        row = rows.get("Hệ số TT hiện hành")
        cell = vn_number(row[1 + 2 * shown_years.index(year)]) if row and year in shown_years else None
        out.append(_item(S, f"Hệ số thanh toán hiện hành {year}", True, cell is not None,
                         abs(cell - ca / cl) <= 0.0051 if cell is not None else None))
    vat = [r for d in ext.get("vat", {}).values() if isinstance(d, dict) for r in d.get("returns") or []
           if r.get("revenue") is not None]
    if vat:
        part = section(md, "#### b. Quy mô", "### 4.")
        out.append(_item(S, "Doanh thu theo tờ khai VAT (nhận xét 3b)", True, "VAT" in part, None))
    return out


# --------------------------------------------------------------------------- #
# 4. Dư nợ tại TCTD
# --------------------------------------------------------------------------- #
def _section_cic(run: dict, ext: dict) -> list[dict]:
    S, out, cic = SECTIONS[3], [], run["corp"].get("cic") or {}
    part = section(run["md"], "### 4.", "### 5.")
    if not cic.get("available"):
        if _values(ext.get("cic", {}), "lenders"):
            out.append(_item(S, "Bản tin CIC", True, "Không có thông tin CIC" not in part, None,
                             "Có file CIC nhưng code không dùng (vd tra cứu > 30 ngày) — xem cic.warnings"))
        return out
    for lender in cic.get("lenders") or []:
        total = lender.get("total")
        printed = f"{total / 1e6:,.0f}".replace(",", ".") if isinstance(total, (int, float)) else ""
        name_shown = lender.get("name", "") in part
        out.append(_item(S, f"Dư nợ tại {lender.get('name')}", True, name_shown,
                         (printed in part) if name_shown and printed else None, f"tổng {printed} triệu"))
    for key, label in (("special_mention", "Nợ cần chú ý"), ("bad_debt", "Nợ xấu")):
        if cic.get(key):
            kv = md_kv(part)
            cell = kv.get(f"Thông tin {label.lower()}", "")
            out.append(_item(S, label, True, _filled(cell) and not cell.startswith("Không"), None))
    return out


# --------------------------------------------------------------------------- #
# 5. Kết luận
# --------------------------------------------------------------------------- #
def _section_conclusion(run: dict, ext: dict) -> list[dict]:
    S, out, corp, md = SECTIONS[4], [], run["corp"], run["md"]
    if any(d.get("has_plan") or d.get("plan_revenue") for d in ext.get("plan", {}).values() if isinstance(d, dict)):
        out.append(_item(S, "Dự phóng theo PAKD (5a)", True, 'class="no-pakd"' not in section(md, "#### a. Dự phóng", "#### b."),
                         None))
    proposal = section(md, "#### b. Đề xuất", "**Giá trị nguồn thu")
    out.append(_item(S, "Đề xuất sử dụng nguồn thu (5b)", True, bool(re.search(r"Đề xuất:", proposal)), None))
    income, group = corp.get("income_estimate") or {}, (corp.get("corp_group") or {}).get("group")
    if group == "Bad corp":
        out.append(_item(S, "Lý do không sử dụng (Bad corp)", True, "Không sử dụng nguồn thu" in md, None))
    elif income.get("value") is not None:
        match = re.findall(r"tỷ lệ góp vốn[^\n]*= \*\*([\d.]+)\*\* triệu", md)
        shown = vn_number(match[-1]) if match else None
        out.append(_item(S, "Giá trị nguồn thu doanh nghiệp", True, shown is not None,
                         abs(shown - income["value"] / 1e6) <= TOL_MILLION if shown is not None else None))
    return out


# --------------------------------------------------------------------------- #
def coverage(run: dict, extractions: dict[str, dict]) -> tuple[list[dict], dict[str, Any]]:
    """(các dòng chấm, tổng hợp) cho một lần chạy. ``extractions`` = {lượt: nội dung *_extraction.json}."""

    rows: list[dict] = []
    for build in (_section_legal, _section_business, _section_financial, _section_cic, _section_conclusion):
        rows += build(run, extractions)
    counted = [r for r in rows if r["co_trong_ho_so"] == "Có"]
    score = sum(r["diem"] for r in counted) / len(counted) if counted else None
    summary: dict[str, Any] = {"do_phu": round(score, 4) if score is not None else None,
                               "so_thong_tin": len(counted), "dat": sum(r["diem"] for r in counted),
                               "dat_nguong_95": "Có" if score is not None and score >= COVERAGE_TARGET else "Không"}
    for sec in SECTIONS:
        part = [r for r in counted if r["muc"] == sec]
        summary[sec] = f"{sum(r['diem'] for r in part)}/{len(part)}" if part else "—"
    return rows, summary
