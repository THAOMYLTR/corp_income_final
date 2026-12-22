"""Cells of "Thẩm định nguồn thu doanh nghiệp" filled in code — BRD 29/10/2026 template.

Rule of thumb: a FACT read off a document, a NUMBER, a CHECK or a GROUP is filled here
(same input → same report). Only what needs reading free text — products / services,
addresses, the business-activity warning and the wording of the conclusion — is left to the
report writer LLM, which sees every value below so its text cannot contradict them.

Sections (search the "# ---- " markers):
  1a. ĐKKD → Điều lệ / Sổ cổ đông → thực địa; T24; "Đăng ký lần đầu … thay đổi lần thứ …";
      status bold red when not operating.
  1b. Members & management: % (sổ cổ đông → điều lệ); chức vụ, quan hệ với KH vay, mức độ ảnh
      hưởng, đánh giá năng lực from the site-visit report. Warnings only when there are some.
  2.  Mô hình HĐKD diagram (calculator/business_model.py).
  3.  a. Cơ cấu tài sản (lines ≥ 20%) + one comment; b. quy mô, tăng trưởng (+x% / -x%), chỉ số.
  4.  Debt table by TCTD + monthly chart (utils/report/visualization/debt_chart.py).
  5.  Dự phóng kinh doanh (PAKD, bảng ngành TCB) and the value of the corporate income.
"""

from __future__ import annotations

import html
import os
import re
from datetime import date
from typing import Any

from src.agents.calculator import business_model, cic_metrics
from src.utils.report.visualization.debt_chart import debt_chart
from src.agents.calculator import financial_metrics as fm
from src.agents.calculator.legal_checks import _cite as cite_record
from src.agents.calculator.legal_checks import is_title_not_name, norm_person, parse_date, same_person
from src.agents.documents.document_matrix import get_type
from src.utils.common import normalize_text

NO_INFO = "Chưa có thông tin"


# [BRD 16/10] 1.1: "ưu tiên ĐKKD, sau đó Điều lệ / Sổ cổ đông / Báo cáo khảo sát thực địa".
LEGAL_DOC_PRIORITY = ("gcn_dkdn", "dieu_le", "so_dang_ky_co_dong", "bao_cao_thuc_dia",
                      "bao_cao_thuc_dia_phap_ly")
NOT_OPERATING = ("tam_ngung", "ngung_hoat_dong", "giai_the", "pha_san")
NOT_OPERATING_LABELS = ("Tạm ngừng hoạt động", "Ngừng hoạt động", "Giải thể", "Phá sản")
# [22/12] Ô "Cảnh báo pháp lý" — mã cảnh báo theo đúng danh sách của Instruction, theo thứ tự in.
LEGAL_WARNING_CODES = ("status_not_active", "site_not_operating", "tax_code_mismatch", "rep_changed_12m",
                       "transfer_12m", "borrower_new_member", "member_mismatch", "pct_mismatch",
                       "ownership_not_100")
# [17/11] Bad corp: chỉ "mã số thuế không đồng nhất giữa các chứng từ"
BAD_CORP_MISMATCH_CODES = ("tax_code_mismatch",)

# Template prefix → field of financial_metrics (figures) or ratio name.
FIGURE_PREFIXES = {
    "TongTaiSan": "total_assets", "TSNH": "current_assets", "TSDH": "non_current_assets",
    "TongNguonVon": "total_capital", "NoPhaiTra": "total_liabilities", "VCSH": "equity",
    "DTT": "net_revenue", "GVHB": "cogs", "LNG": "gross_profit", "DTTC": "financial_income",
    "CPTC": "financial_expenses", "CPQL": "admin_expenses", "CPBH": "selling_expenses",
    "LNThuan": "operating_profit", "LNTT": "profit_before_tax", "LNST": "profit_after_tax",
}
RATIO_PREFIXES = {"BienDongDT": "revenue_growth", "ROS": "ros", "CurrentRatio": "current_ratio"}
FINANCIAL_NAME = re.compile(
    r"^(" + "|".join(sorted({**FIGURE_PREFIXES, **RATIO_PREFIXES}, key=len, reverse=True))
    + r")(\d{4}|Current|N-1|N-2|N1|N2)$"
)


# --------------------------------------------------------------------------- #
# small helpers
# --------------------------------------------------------------------------- #
def _summary_value(items: dict, field: str) -> Any:
    for entry in items[1]["summary"].values():
        if entry.get("field") == field:
            return entry.get("value")
    return None


def _pick_by_document(records: list[dict], field: str) -> tuple[Any, str]:
    """[BRD 16/10] First non-empty value following LEGAL_DOC_PRIORITY, then any other document."""

    order = {t: i for i, t in enumerate(LEGAL_DOC_PRIORITY)}
    legal = [r for r in records if r.get("pass") == "legal_basic"]
    for record in sorted(legal, key=lambda r: order.get(r.get("document_type"), 50)):
        value = record["data"].get(field)
        if value not in (None, "", [], {}):
            if isinstance(value, list):
                value = ", ".join(str(v.get("name") if isinstance(v, dict) else v) for v in value)
            return value, record.get("document", "")
    return None, ""


# [BRD 27/10] Short names of the documents, for "không khớp ở bộ hồ sơ nào" in the legal comment.
DOC_SHORT = {
    "gcn_dkdn": "ĐKKD", "dieu_le": "Điều lệ", "so_dang_ky_co_dong": "Sổ cổ đông",
    "chuyen_nhuong_von": "HĐ chuyển nhượng vốn", "quyet_dinh_bo_nhiem": "QĐ bổ nhiệm",
    "tra_cuu_dkdn": "Tra cứu thuế/ĐKDN", "du_lieu_noi_bo": "Dữ liệu nội bộ",
    "bao_cao_thuc_dia": "Báo cáo thực địa", "bao_cao_thuc_dia_phap_ly": "Báo cáo thực địa",
    "internal_data": "Dữ liệu nội bộ", "external_data": "Tra cứu bên ngoài",
}
# mismatch code → (pass, field) whose values differ
MISMATCH_FIELDS = {
    "tax_code_mismatch": ("legal_basic", "tax_code"), "name_mismatch": ("legal_basic", "company_name"),
    "address_mismatch": ("legal_basic", "head_office_address"),
    "establishment_mismatch": ("legal_basic", "establishment_date"),
    "rep_mismatch": ("legal_basic", "legal_representatives"),
}


def _doc_short(record: dict) -> str:
    kind = record.get("document_type") or ""
    doc = get_type(kind)
    return DOC_SHORT.get(kind) or (doc.short_label if doc else "") or record.get("document") or "?"


def _members_differ(records: list[dict], by_pct: bool) -> str:
    """[22/12] Thành viên / tỷ lệ góp vốn khác nhau giữa Điều lệ, Sổ cổ đông, thực địa — tên loại hồ sơ, không tên file.

    by_pct: 'Nguyễn A: 60% (Điều lệ) ≠ 55% (Báo cáo thực địa)'; otherwise 'Sổ cổ đông thiếu Trần B'.
    """

    from src.agents.calculator.legal_checks import MEMBER_COMPARE_TYPES, norm_person, parse_pct

    docs: dict[str, dict[str, tuple[str, float | None]]] = {}
    for record in records:
        if record.get("pass") != "shareholders" or record.get("document_type") not in MEMBER_COMPARE_TYPES:
            continue
        label = DOC_SHORT.get(record.get("document_type"), record.get("document_type"))
        for member in record["data"].get("members") or []:
            if isinstance(member, dict) and norm_person(member.get("name")):
                docs.setdefault(label, {})[norm_person(member.get("name"))] = (
                    str(member.get("name")), parse_pct(member.get("ownership_pct")))
    if by_pct:
        people: dict[str, dict[float, list[str]]] = {}
        names: dict[str, str] = {}
        for label, members in docs.items():
            for key, (name, pct) in members.items():
                if pct is not None:
                    people.setdefault(key, {}).setdefault(round(pct, 2), []).append(label)
                    names.setdefault(key, name)
        return "; ".join(f"{names[k]}: " + " ≠ ".join(f"{p:g}% ({', '.join(sorted(set(l)))})".replace(".", ",")
                                                      for p, l in sorted(v.items()))
                         for k, v in people.items() if len(v) > 1)
    everyone = {k: n for members in docs.values() for k, (n, _) in members.items()}
    return "; ".join(f"{label} thiếu {', '.join(everyone[k] for k in sorted(set(everyone) - set(members)))}"
                     for label, members in docs.items() if set(everyone) - set(members))


def _where_differs(records: list[dict], code: str) -> str:
    """'0101234567 (ĐKKD, Điều lệ) ≠ 0109999999 (Tra cứu thuế/ĐKDN)' — no file names, no folders."""

    pass_name, field = MISMATCH_FIELDS[code]
    groups: dict[str, tuple[str, list[str]]] = {}
    for record in records:
        if record.get("pass") not in (pass_name, "legal_rep" if field == "legal_representatives" else ""):
            continue
        value = record["data"].get(field)
        if isinstance(value, list):
            value = ", ".join(str(v.get("name") if isinstance(v, dict) else v) for v in value if v)
        if value in (None, ""):
            continue
        key = (norm_person if field == "legal_representatives" else normalize_text)(str(value))
        shown, docs = groups.setdefault(key, (str(value), []))
        if _doc_short(record) not in docs:
            docs.append(_doc_short(record))
    return " ≠ ".join(f"{shown} ({', '.join(docs)})" for shown, docs in groups.values()) if len(groups) > 1 else ""


def _codes(items: dict, *numbers: int) -> dict[str, dict]:
    return {f["code"]: f for n in numbers for f in items[n]["findings"]}


def _relations(records: list[dict[str, Any]]) -> dict[str, list[str]]:
    """Relations between members — ONE phrase per pair of people on each person's row.

    Documents often state the same pair both ways ("A là vợ của B", "B là chồng của A").
    For the row of person P and another person Q the phrase is, in this order of preference:
      1. "<quan hệ> của Q"  — a document says what P is to Q (P = member_a), e.g. "vợ của B";
      2. "Q là <quan hệ>"   — only if no document says that, e.g. "B là chồng".
    The field report (thực địa) is read first, as the BRD asks.
    """

    own: dict[tuple[str, str], str] = {}        # (P, Q) → "<quan hệ> của Q"
    other: dict[tuple[str, str], str] = {}      # (P, Q) → "Q là <quan hệ>"
    shareholders = [r for r in records if r.get("pass") == "shareholders"]
    shareholders.sort(key=lambda r: 0 if r.get("source") == "field" else 1)
    for record in shareholders:
        for rel in record["data"].get("relationships") or []:
            if not isinstance(rel, dict) or not rel.get("member_a") or not rel.get("member_b"):
                continue
            relation = rel.get("relation") or "có quan hệ"
            a, b = rel["member_a"], rel["member_b"]
            pa, pb = norm_person(a), norm_person(b)
            own.setdefault((pa, pb), f"{relation} của {b}")
            other.setdefault((pb, pa), f"{a} là {relation}")
    found: dict[str, list[str]] = {}
    for (person, partner), text in {**other, **own}.items():   # own phrase wins for the same pair
        found.setdefault(person, []).append(text)
    return found


def _html_cell(text: str, rowspan: int = 1) -> str:
    return f'<td rowspan="{rowspan}">{text}</td>' if rowspan > 1 else f"<td>{text}</td>"


def _html_cells(values: list[Any], escape: bool = True) -> str:
    return "".join(_html_cell(html.escape(str(v)) if escape else str(v)) for v in values)


def _html_lines(lines: list[str]) -> str:
    """Comment lines inside one table cell (no Markdown there)."""
    return "<br>".join("- " + html.escape(line) for line in lines)


def _field_people(records: list[dict[str, Any]]) -> dict[str, dict[str, Any]]:
    """[BRD 29/10] People described by the site-visit report (shareholders pass, "people")."""

    found: dict[str, dict[str, Any]] = {}
    for record in records:
        if record.get("pass") != "shareholders" or record.get("source") != "field":
            continue
        for person in record["data"].get("people") or []:
            # [13/11] bỏ "tên" chỉ là chức danh ("Giám đốc"); gộp tên lệch họ do OCR — chỉ giữa hai văn bản khác nhau
            if isinstance(person, dict) and person.get("name") and not is_title_not_name(person["name"]):
                doc = cite_record(record)
                key = norm_person(person["name"])
                if key not in found:
                    key = next((k for k, v in found.items() if v["_doc"] != doc and same_person(k, key)), key)
                entry = found.setdefault(key, {"name": person["name"], "_doc": doc})
                for field in ("position", "relation_to_borrower", "influence", "assessment"):
                    if not entry.get(field) and person.get(field):
                        entry[field] = " ".join(str(person[field]).split())
    return found


def _position(position: Any, rep: dict | None, pct: Any) -> str:
    """Chức vụ: as the site-visit report says, else the legal-rep title, else "Thành viên góp vốn"."""

    text = str(position or (rep or {}).get("title") or "").strip()
    if rep and "đại diện" not in text.lower():
        text = f"{text} kiêm người đại diện theo pháp luật" if text else "Người đại diện theo pháp luật"
    return text or ("Thành viên góp vốn" if pct else "—")


def _relation_to_borrower(records: list[dict[str, Any]], key: str, borrowers: set[str]) -> str:
    """When the site-visit report says nothing: "KH vay", "<quan hệ> KH vay", else the relations found."""

    if key in borrowers:
        return "KH vay (người đứng ra vay)"
    for record in records:
        if record.get("pass") != "shareholders":
            continue
        for rel in record["data"].get("relationships") or []:
            if not isinstance(rel, dict) or not rel.get("relation"):
                continue
            a, b = norm_person(rel.get("member_a")), norm_person(rel.get("member_b"))
            if a == key and b in borrowers:
                return f"{rel['relation'].strip().capitalize()} KH vay"
            if b == key and a in borrowers:
                return f"KH vay là {rel['relation'].strip()}"
    return "; ".join(_relations(records).get(key, [])) or "—"


def _ratio_text(name: str, value: float | None) -> str:
    if value is None:
        return "—"
    return f"{value:.2f}".replace(".", ",") if name == "current_ratio" else fm.pct(value)


def _age(founded: date | None, as_of: date) -> str:
    if not founded:
        return ""
    months = (as_of.year - founded.year) * 12 + as_of.month - founded.month - (as_of.day < founded.day)
    return f"{months // 12} năm {months % 12} tháng" if months >= 0 else ""


def borrower_ownership(items: dict, borrower_names: list[str]) -> float | None:
    """Total % the individual borrower(s) hold, when printed or computed."""

    total, found = 0.0, False
    for row in items[2]["summary"].get("borrowers") or []:
        if row.get("ownership_pct") is not None:
            total += float(row["ownership_pct"])
            found = True
    return total if found else None


def business_type(records: list[dict]) -> tuple[str, str]:
    """[BRD 16/10] Loại hình chính (field report / internal first) for the bureau threshold."""

    ranked = sorted((r for r in records if r.get("pass") == "legal_basic"),
                    key=lambda r: {"field": 0, "internal": 1}.get(r.get("source"), 2))
    for record in ranked:
        if record["data"].get("business_type"):
            return record["data"]["business_type"], record["data"].get("business_type_note") or ""
    return "", ""


# --------------------------------------------------------------------------- #
# corp group — mục 5 "Phân nhóm doanh nghiệp"
# --------------------------------------------------------------------------- #
def first_registration_text(records: list[dict], items: dict | None = None) -> tuple[date | None, str]:
    """[05/11, sửa 02/12] (ngày, chữ hiển thị dd/mm/yyyy) của lần đăng ký ĐẦU TIÊN = ngày thành lập SỚM NHẤT các hồ sơ ghi.

    Điều lệ / hồ sơ thay đổi có thể ghi ngày của lần sửa đổi (vd 26/12/2025) trong khi ĐKKD ghi
    "đăng ký lần đầu 26/12/2022" — thời gian thành lập tính từ ngày đầu tiên.

    [Sửa 02/12] Hồ sơ chỉ ghi năm ("2015") hoặc tháng/năm ("03/2015"): trước đây đọc thành 01/01/2015 /
    01/03/2015, luôn là ngày sớm nhất nên thắng ngày đầy đủ của ĐKKD (vd ĐKKD 26/12/2015 + báo cáo thực
    địa "2015" → in "01/01/2015"). Nay:
    - ngày đầy đủ (dd/mm/yyyy) được ưu tiên; ngày ghi thiếu chỉ thắng khi CẢ giai đoạn đó nằm trước
      ngày đầy đủ sớm nhất (vd "2014" trước "26/12/2015");
    - hiển thị dd/mm/yyyy: có đủ ngày tháng năm thì hiện đủ; chỉ có năm thì hiện 01/01/<năm>
      (yêu cầu 02/12); chỉ có tháng/năm thì 01/<tháng>/<năm>. Ngày dùng để tính = đầu giai đoạn.
    """

    texts = [str(r["data"].get("establishment_date") or "").strip() for r in records
             if r.get("pass") == "legal_basic" and isinstance(r.get("data"), dict)]
    if not any(texts) and items is not None:
        texts = [str(_summary_value(items, "establishment_date") or "").strip()]
    candidates = []                                    # (đầu giai đoạn, cuối giai đoạn, chữ)
    for text in filter(None, texts):
        start, end = parse_date(text), parse_date(text, end_of_period=True)
        if start:
            candidates.append((start, end, f"{start:%d/%m/%Y}"))
    full = [c for c in candidates if c[0] == c[1]]
    best = min(full) if full else None
    for start, end, text in sorted(c for c in candidates if c[0] != c[1]):
        if best is None or end < best[0]:              # ghi thiếu: chỉ thắng khi cả giai đoạn sớm hơn
            best = (start, end, text)
            break
    return (best[0], best[2]) if best else (None, "")


def first_registration(records: list[dict], items: dict | None = None) -> date | None:
    """Ngày đăng ký lần đầu (dùng cho luật thành lập < 12 tháng). Xem ``first_registration_text``."""

    return first_registration_text(records, items)[0]


def corp_group(items: dict, financials: dict, cic: dict, as_of: date,
               records: list[dict] | None = None) -> dict[str, Any]:
    """[17/11] Bad corp if ANY criterion: DN không hoạt động (tra cứu thuế / thẩm định thực tế), MST không
    đồng nhất giữa các chứng từ, thành lập < 12 tháng, Bad finance, Bad bureau.
    Good corp = Good finance AND Good bureau AND not Bad corp; else Normal corp."""

    codes = _codes(items, 1)
    bad: list[str] = []
    if "status_not_active" in codes:
        bad.append("Pháp lý: " + codes["status_not_active"]["message"])
    # [17/11] chỉ mã số thuế không đồng nhất giữa các chứng từ → Bad corp. [22/12] Lệch tên, TSC, NĐDPL,
    # ngày thành lập không còn trong danh sách Cảnh báo pháp lý của Instruction (vẫn có trong dữ liệu cho LLM).
    for code in BAD_CORP_MISMATCH_CODES:
        if code in codes:
            bad.append("Pháp lý: " + codes[code]["message"])
    founded = first_registration(records or [], items)          # [05/11] ngày đăng ký lần đầu
    if founded and (as_of - founded).days < 365:
        bad.append(f"Pháp lý: thời gian thành lập dưới 12 tháng (thành lập {founded:%d/%m/%Y})")
    if "site_not_operating" in codes:
        bad.append("Hoạt động kinh doanh: " + codes["site_not_operating"]["message"])
    if financials["group"] == "Bad finance":
        bad.append("Tài chính: thuộc nhóm Bad finance — " + financials["group_reason"])
    if cic["group"] == "Bad bureau":
        bad.append("Tín dụng: thuộc nhóm Bad bureau — " + cic["group_reason"])
    if bad:
        group = "Bad corp"
    elif financials["group"] == "Good finance" and cic["group"] == "Good bureau":
        group = "Good corp"
    else:
        group = "Normal corp"
    return {"group": group, "bad_reasons": bad,
            "finance": f"{financials['group']} ({financials['group_reason']})",
            "bureau": f"{cic['group']} ({cic['group_reason']})"}


# --------------------------------------------------------------------------- #
# small table builders
# --------------------------------------------------------------------------- #
def _pipe_row(values: list[Any]) -> str:
    """One row of a Markdown table: no "|" or line break inside a cell."""

    def cell(value: Any) -> str:
        return str("—" if value is None else value).replace("|", "/").replace("\n", "<br>")
    return "| " + " | ".join(cell(v) for v in values) + " |"


def _html_row(values: list[Any]) -> str:
    def cell(value: Any) -> str:
        return html.escape(str("—" if value is None else value)).replace("\n", "<br>")
    return "<tr>" + "".join(f"<td>{cell(v)}</td>" for v in values) + "</tr>"


PLAN_FIELDS = ("plan_revenue", "plan_profit_after_tax", "plan_year", "plan_cogs", "basis")


def pick_plan(records: list[dict[str, Any]]) -> dict[str, Any] | None:
    """The customer's business plan: the most complete document with planned revenue.

    [08/12] Every file classified "Đề nghị cấp tín dụng" runs the plan pass (giấy đề nghị vay vốn,
    PAKD, tờ trình…). The first one with revenue used to win, so a request letter with only
    revenue / COGS could hide the full plan (5a then lost LNST KH, the plan year and the basis
    when the file order changed). Planned revenue still comes first; ties keep document order.
    """

    plans = [r["data"] for r in records if r.get("pass") == "plan" and r["data"].get("has_plan")]

    def rank(plan: dict[str, Any]) -> tuple[int, int]:
        filled = sum(1 for key in PLAN_FIELDS if plan.get(key) not in (None, "", []))
        return (0 if plan.get("plan_revenue") else 1, -filled)

    plans.sort(key=rank)
    return plans[0] if plans else None


# --------------------------------------------------------------------------- #
# main builder
# --------------------------------------------------------------------------- #
def build_appendix_context(result: dict[str, Any], records: list[dict[str, Any]],
                           financials: dict[str, Any], as_of: date,
                           cic: dict[str, Any] | None = None,
                           corp: dict[str, Any] | None = None,
                           income: dict[str, Any] | None = None,
                           industry: dict[str, Any] | None = None) -> dict[str, str]:
    items = result["items"]
    borrower_names = result["meta"]["borrower_names"]
    borrowers = {norm_person(n) for n in borrower_names}
    codes = _codes(items, 1, 2, 3)
    ctx: dict[str, str] = {}

    # ---- 1a. Thông tin cơ bản ----------------------------------------------------
    # [05/11] Bảng 1a chỉ ghi giá trị — chỗ không khớp giữa các nguồn đã nằm ở "Cảnh báo pháp lý" (1b).
    def legal_cell(field: str) -> str:
        value, _ = _pick_by_document(records, field)
        value = value or _summary_value(items, field)
        return str(value) if value else NO_INFO

    company, _ = _pick_by_document(records, "company_name")
    company = company or _summary_value(items, "company_name") or "Doanh nghiệp"
    ctx["TenDoanhNghiep"] = legal_cell("company_name")
    ctx["MST"] = legal_cell("tax_code")
    ctx["NguoiDaiDien"] = legal_cell("legal_representatives")
    t24, _ = _pick_by_document(records, "t24_id")
    ctx["T24ID"] = str(t24) if t24 else "Chưa có thông tin (tra cứu MST trên T24)"
    # [05/11, sửa 02/12] ngày đăng ký lần đầu = ngày sớm nhất các hồ sơ ghi; hồ sơ chỉ ghi năm không còn
    # thắng ngày đầy đủ của ĐKKD; chỉ có năm → 01/01/<năm> (first_registration_text)
    founded, founded_text = first_registration_text(records, items)
    if not founded:
        founded_text, _ = _pick_by_document(records, "establishment_date")
        founded_text = str(founded_text or _summary_value(items, "establishment_date") or "")
        founded = parse_date(founded_text)
    number, _ = _pick_by_document(records, "registration_change_number")
    latest, _ = _pick_by_document(records, "latest_change_date")
    note = "; ".join(x for x in (
        f"Đăng ký lần đầu {founded_text}" if founded_text else "",
        "thay đổi lần thứ " + " ".join(y for y in (str(number) if number not in (None, "") else "",
                                                   f"ngày {latest}" if latest else "") if y)
        if number not in (None, "") or latest else "") if x)
    ctx["NamThanhLap"] = f"{founded.year} ({note})" if founded else note or NO_INFO
    status = _summary_value(items, "operating_status")
    if not status:
        ctx["TinhTrangHoatDong"] = "Chưa có kết quả tra cứu (masothue.com / Cổng ĐKDN)"
    elif status in NOT_OPERATING_LABELS or "status_not_active" in codes:
        # "Bôi đỏ, đậm nếu doanh nghiệp không hoạt động / tạm dừng hoạt động"
        ctx["TinhTrangHoatDong"] = f'<b><span style="color:#C00000">{status}</span></b>'
    else:
        ctx["TinhTrangHoatDong"] = str(status)

    # ---- 1b. Thành viên góp vốn & người đại diện theo pháp luật [BRD 29/10] ----------
    # Tỷ lệ góp vốn: same logic as before (sổ cổ đông → điều lệ, legal_checks.py).
    # Chức vụ, mối quan hệ, mức độ ảnh hưởng, đánh giá năng lực: from the site-visit report.
    reps = {norm_person(r.get("name")): r for r in items[3]["summary"].get("legal_representatives", [])}
    people = _field_people(records)
    rows: list[list[str]] = []
    seen: dict[str, str] = {}                   # tên đã có dòng → văn bản của dòng đó

    # [13/11] Khớp tên: chính xác (bỏ dấu) trước; lệch họ do OCR (PHAN / PHẠM) chỉ khi hai tên ở HAI VĂN BẢN
    # KHÁC NHAU — cùng một văn bản thì "Phan Văn A" và "Phạm Văn A" là hai người.
    def match(table: dict, key: str, doc: str, doc_of) -> Any:
        if key in table:
            return table[key]
        return next((v for k, v in table.items() if doc_of(v) != doc and same_person(k, key)), None)

    def is_seen(key: str, doc: str) -> bool:
        return key in seen or any(d != doc and same_person(k, key) for k, d in seen.items())

    candidates = ({norm_person(m.get("name")) for m in items[2]["summary"].get("members", [])}
                  | set(reps) | set(people))
    # người vay khớp chính xác một dòng thì chỉ đánh dấu dòng đó; không khớp chính xác mới xét lệch họ
    exact_borrowers = {b for b in borrowers if b in candidates}
    fuzzy_borrowers = borrowers - exact_borrowers

    def person_row(name: str, pct: Any, doc: str, is_member: bool = False) -> list[str]:
        key = norm_person(name)
        seen.setdefault(key, doc)
        info = match(people, key, doc, lambda v: v.get("_doc")) or {}
        # [Template 12/11] "(*)" sau tên người đứng ra vay
        is_borrower = key in exact_borrowers or any(same_person(key, b) for b in fuzzy_borrowers)
        mark = " (*)" if key and is_borrower else ""
        # [Sửa 13/11] Thành viên góp vốn chưa rõ tỷ lệ → "—" (trước đây ghi "0", trông như không góp vốn);
        # người không có trong danh sách thành viên (đại diện PL, ban lãnh đạo) vẫn ghi "0".
        if pct is not None:
            pct_text = f"{float(pct):g}".replace(".", ",")
        elif is_member or "gop von" in normalize_text(str(info.get("position") or "")):
            pct_text = "—"
        else:
            pct_text = "0"
        return [(name or NO_INFO) + mark,
                pct_text,
                _position(info.get("position"), match(reps, key, doc, lambda v: v.get("source")), pct),
                info.get("relation_to_borrower") or _relation_to_borrower(records, key, borrowers),
                info.get("influence") or "—",
                info.get("assessment") or "—"]

    members = sorted(items[2]["summary"].get("members", []),
                     key=lambda m: -(m.get("ownership_pct") or 0))
    for member in members:
        rows.append(person_row(member.get("name"), member.get("ownership_pct"), member.get("source", ""),
                               is_member=True))
    for key, rep in reps.items():               # legal representatives without capital
        if key and not is_seen(key, rep.get("source", "")):
            rows.append(person_row(rep.get("name"), None, rep.get("source", "")))
    for key, info in people.items():            # management named only in the site-visit report
        if key and not is_seen(key, info.get("_doc", "")):
            rows.append(person_row(info.get("name"), None, info.get("_doc", "")))
    ctx["RowsThanhVien"] = "\n".join(_pipe_row(r) for r in rows or [[NO_INFO, "—", "—", "—", "—", "—"]])
    if any(r[0].endswith(" (*)") for r in rows):
        ctx["RowsThanhVien"] += "\n\n_(*) Người đứng ra vay._"

    # ---- Cảnh báo pháp lý: shown only when there is one (no file names, no folders) ----
    # [22/12] Đúng danh sách "Cảnh báo pháp lý" của Instruction: chưa xác định KH vay; không hoạt động theo tra cứu
    # MST / theo thực địa; MST không đồng nhất; thay đổi NĐDPL / thành viên góp vốn 12 tháng; thành viên, tỷ lệ góp
    # vốn không đồng nhất giữa Điều lệ, Sổ cổ đông, thực địa; tổng tỷ lệ ≠ 100%.
    warn = []
    if not borrower_names:
        warn.append("Chưa xác định được KH cá nhân vay vốn trong hồ sơ vay vốn — kiểm tra lại hoặc khai báo "
                    "BORROWER_NAMES")
    by_code = {f["code"]: f for n in (1, 2, 3) for f in items[n]["findings"]}
    for code in LEGAL_WARNING_CODES:
        finding = by_code.get(code)
        if not finding:
            continue
        where = (_where_differs(records, code) if code == "tax_code_mismatch"
                 else _members_differ(records, by_pct=code == "pct_mismatch")
                 if code in ("member_mismatch", "pct_mismatch") else "")
        warn.append(finding["message"] + (f": {where}" if where else ""))
    ctx["CanhBaoPhapLy"] = ("**Cảnh báo pháp lý:**\n\n" + "\n".join(f"- {w}" for w in warn)) if warn else ""

    # ---- 2. Mô hình HĐKD ------------------------------------------------------------
    ctx["MoHinhHDKD"] = (business_model.diagram(str(company), records)
                         or "Chưa có thông tin đối tác đầu vào / đầu ra trong hồ sơ")

    # ---- 3. Tài chính [BRD 29/10] ---------------------------------------------------
    ctx["NguonTaiChinh"] = fm.sources_text(financials)
    for name, field in FIGURE_PREFIXES.items():
        for label, fig in financials["years"].items():
            ctx[f"{name}{label}"] = fm.fmt(fig.get(field))
    for name, ratio in RATIO_PREFIXES.items():
        for label, values in financials["ratios"].items():
            ctx[f"{name}{label}"] = _ratio_text(ratio, values.get(ratio))
    # Relative years: N-1 = latest full year with a BCTC (else the year before the loan
    # date), N-2 = the year before it. Cells: {{DTTN-1}}, {{TongTaiSanN-2}}, {{ROSN-1}} …
    n1 = financials.get("latest_year") or str(as_of.year - 1)
    n2 = str(int(n1) - 1)
    ctx["Nam-1"], ctx["Nam-2"] = n1, n2
    for prefix in (*FIGURE_PREFIXES, *RATIO_PREFIXES):
        for alias, year in (("N-1", n1), ("N-2", n2), ("N1", n1), ("N2", n2)):
            ctx[f"{prefix}{alias}"] = ctx.get(f"{prefix}{year}", "—")
    f1, f2 = financials["years"].get(n1) or {}, financials["years"].get(n2) or {}
    cic = cic or {"available": False}

    # a. Cơ cấu tài sản, nguồn vốn — Tổng tài sản + lines ≥ 20%; one comment cell for the table
    def share(fig: dict, value: float | None) -> str:
        total = fig.get("total_assets")
        return fm.pct(value / total) if value is not None and total else "—"

    lines = [("Tổng tài sản", "total_assets")] + fm.asset_lines(financials, (n2, n1))
    # [Template final 13/11] Nhận xét 3a, đúng thứ tự: (1) hệ số thanh toán hiện hành,
    # (2) cảnh báo dấu hiệu bất thường BCTC (nếu có). Không còn nhận xét phù hợp ngành.
    remarks = [x for x in (fm.current_ratio_remark(financials),) if x]
    remarks += [f"⚠ {w}" for w in financials["bs_warnings"]]
    remarks = remarks or ["Chưa có bảng cân đối kế toán để đánh giá"]
    # [05/11] last row: hệ số thanh toán hiện hành của từng năm (no "% Tỷ trọng")
    ratio = lambda year: _ratio_text("current_ratio", (financials["ratios"].get(year) or {}).get("current_ratio"))
    # [Template final 13/11] mỗi năm một cột "% Tỷ trọng": N-2 | % | N-1 | %
    cell_rows = [[label, fm.fmt(fm.asset_value(f2, field)), share(f2, fm.asset_value(f2, field)),
                  fm.fmt(fm.asset_value(f1, field)), share(f1, fm.asset_value(f1, field))] for label, field in lines]
    cell_rows.append(["Hệ số TT hiện hành", ratio(n2), "", ratio(n1), ""])
    rows = [_html_cells(cells) + (_html_cell(_html_lines(remarks), rowspan=len(cell_rows)) if i == 0 else "")
            for i, cells in enumerate(cell_rows)]
    ctx["RowsCoCau"] = "\n".join(f"<tr>{r}</tr>" for r in rows)

    # b. Quy mô & tăng trưởng & chỉ số — "Tăng/giảm" = năm sau / năm trước − 1, signed
    r1, r2 = financials["ratios"].get(n1) or {}, financials["ratios"].get(n2) or {}
    lnst1, lnst2 = f1.get("profit_after_tax"), f2.get("profit_after_tax")
    growth_rows = [
        ["Doanh thu thuần", fm.fmt(f2.get("net_revenue")), fm.fmt(f1.get("net_revenue")),
         fm.signed_pct(r1.get("revenue_growth"))],
        ["LNST", fm.fmt(lnst2), fm.fmt(lnst1),
         fm.signed_pct(lnst1 / lnst2 - 1) if None not in (lnst1, lnst2) and lnst2 > 0 else "—"],
        ["LN sau thuế / DTT", _ratio_text("ros", r2.get("ros")), _ratio_text("ros", r1.get("ros")), ""],
    ]
    # [Template 05/11] Nhận xét 3b, đúng thứ tự: đánh giá bắt buộc (VAT, phân khúc, chất lượng LN,
    # ROS so với ngành) → cảnh báo (DTT ≠ VAT, lãi vay ≠ dư nợ CIC × 6–14%, thuế ≠ 20%,
    # lỗi đọc số) → trạng thái (lãi vay / LN gộp > 50%). Không có thì không ghi.
    vat = financials.get("vat") or {}
    remarks = [vat["text"]] if vat.get("text") else []
    revenue1 = f1.get("net_revenue")
    if revenue1 is not None:
        remarks.append(f"Doanh thu thuần năm {n1} đạt {fm.fmt(revenue1)} triệu đồng, thuộc phân khúc "
                       f"{fm.segment_code(financials)} theo phân loại doanh nghiệp TCB")
    remarks += [x for x in (fm.earnings_quality_remark(financials),
                            fm.ros_vs_industry_remark(financials, (industry or {}).get("ros"))) if x]
    remarks += [f"⚠ {w}" for w in financials["pl_warnings"]
                if any(k in w for k in ("tờ khai VAT cùng kỳ", "Thuế TNDN", "nghi đọc sai số liệu"))]
    interest = fm.interest_vs_cic(financials, cic.get("avg_balance_12m"))
    if interest:
        remarks.append(f"⚠ {interest}")
    remarks += [w for w in financials["status_remarks"] if w.startswith("Chi phí lãi vay / LN gộp")]
    remarks = remarks or ["Chưa có BCTC để đánh giá"]
    ctx["RowsTangTruong"] = "\n".join(
        "<tr>" + _html_cells(r) + (_html_cell(_html_lines(remarks), rowspan=len(growth_rows)) if i == 0 else "")
        + "</tr>" for i, r in enumerate(growth_rows))

    # ---- 4. Dư nợ tại TCTD [BRD 29/10] ------------------------------------------------
    if cic.get("available"):
        ctx["BangDuNoTCTD"] = debt_table(cic)
        ctx["BieuDoDuNo"] = debt_chart(cic.get("monthly") or [], cic.get("avg_balance_12m"))
        ctx["SpecialMention"] = cic_metrics.describe_items(cic["special_mention"],
                                                           "nợ cần chú ý trong 12 tháng gần nhất")
        ctx["BadDebt"] = cic_metrics.describe_items(cic["bad_debt"], "nợ xấu trong 05 năm gần nhất")
    else:
        none = "Không có thông tin CIC"                          # [Template 05/11]
        ctx.update({"BangDuNoTCTD": none, "BieuDoDuNo": "", "SpecialMention": none, "BadDebt": none})

    # ---- 5. Kết luận: dự phóng kinh doanh (PAKD), giá trị nguồn thu -----------------
    ctx.update(plan_cells(pick_plan(records), financials, n1, industry))
    if corp and income is not None:
        ctx["KetLuan"] = income_block(corp, income)
    return ctx


def debt_table(cic: dict[str, Any]) -> str:
    """[BRD 29/10] "Tổng thông tin dư nợ DN": one column per TCTD + Tổng (one line of HTML).

    Rows: Ngắn hạn, Dài hạn, Cho thuê TC, (Dư nợ khác if any), Tổng, %, Trung bình dư nợ 12 tháng,
    Cam kết ngoại bảng (*), Tổng giá trị TSBĐ theo CIC (**). Below: footnotes, bản tin date, warnings.
    """

    lenders = cic.get("lenders") or []
    grand = sum(l["total"] for l in lenders)
    head = "<tr><th>Chỉ tiêu</th>" + "".join(f"<th>{html.escape(l['name'])}</th>" for l in lenders) + "<th>Tổng</th></tr>"

    def money_row(label: str, field: str) -> str:
        values = [l[field] for l in lenders]
        return "<tr>" + _html_cells([label] + [fm.fmt(v) for v in values] + [fm.fmt(sum(values))]) + "</tr>"

    body = [money_row("Ngắn hạn", "short_term"), money_row("Dài hạn", "long_term"),
            money_row("Cho thuê TC", "finance_lease")]
    if any(l["other"] for l in lenders):
        body.append(money_row("Dư nợ khác", "other"))
    body.append("<tr>" + _html_cells(["<b>Tổng</b>"] + [fm.fmt(l["total"]) for l in lenders] + [fm.fmt(grand)],
                                     escape=False) + "</tr>")
    body.append("<tr>" + _html_cells(["%"] + [fm.pct(l["total"] / grand) if grand else "—" for l in lenders]
                                     + ["100%" if grand else "—"]) + "</tr>")
    # [05/11] Trung bình dư nợ 12 tháng, cam kết ngoại bảng, TSBĐ: chỉ số tổng — ô tên chỉ tiêu
    # gộp (colspan) qua các cột ngân hàng để hiện đủ tên.
    def total_row(label: str, total: str) -> str:
        return (f'<tr><td colspan="{1 + len(lenders)}">{html.escape(label)}</td>'
                f"<td>{html.escape(total)}</td></tr>")

    body.append(total_row("Trung bình dư nợ 12 tháng gần nhất", fm.fmt(cic.get("avg_balance_12m"))))
    with_commitment = [l["name"] for l in lenders if l["off_balance"]]
    if with_commitment:                               # [Template 05/11] no commitment → no row
        body.append(total_row(f"Cam kết ngoại bảng tại: {', '.join(with_commitment)} (*)",
                              fm.fmt(sum(l["off_balance"] for l in lenders))))
    body.append(total_row("Tổng giá trị TSBĐ theo CIC (**)",
                          fm.fmt(cic["rows"]["Total"]["collateral"]) if cic.get("has_r20") else "—"))
    # [Sửa 29/10] footnote + ONE line on whether the CIC used is valid (no repeated CIC warnings)
    validity = cic.get("validity") or ""
    notes = [("(*) Không cộng vào Tổng dư nợ. " if with_commitment else "")
             + "(**) Theo bản tin R20, cộng theo mã tài sản (một tài sản chỉ tính một lần)."]
    if cic.get("usd_converted"):                      # [10/12]
        notes.append("Dư nợ USD quy đổi theo tỷ giá 26.000 VND/USD, cộng vào dư nợ VND.")
    notes += [("⚠ " if "chưa hợp lệ" in validity else "") + validity] if validity else []
    return ("<table>" + head + "".join(body) + "</table>"
            + "".join(f"<br><i>{html.escape(n)}</i>" for n in notes))


def plan_cells(plan: dict[str, Any] | None, financials: dict[str, Any], n1: str,
               industry: dict[str, Any] | None = None) -> dict[str, str]:
    """[BRD 29/10] Cells of "a. Dự phóng kinh doanh (nếu có)".

    TH = BCTC năm N-1; KH = phương án kinh doanh; Tăng/giảm = KH / TH − 1.
    Theo am hiểu ngành TCB = ROS và tăng trưởng của ngành (bảng ngành TCB, theo phân khúc);
    theo dự phóng: ROS = LNST KH / DTT KH, tăng trưởng = DTT KH / DTT TH − 1.
    """

    cells = {"PAKD_NamKeHoach": "", "_has_plan": ""}
    fig = financials["years"].get(n1) or {}
    cells["Nganh_ROS"] = fm.pct(industry.get("ros")) if industry and industry.get("ros") is not None else "—"
    cells["Nganh_TangTruong"] = fm.pct(industry.get("growth")) if industry and industry.get("growth") is not None else "—"
    cells["Nganh_CoSo"] = (f"Bảng ngành TCB: {industry['name']} — phân khúc {industry.get('segment') or 'SME'}"
                           if industry else "Chưa xác định ngành theo bảng ngành TCB")
    if not plan:
        for key in ("DTT", "GV", "LNST"):
            cells[f"PAKD_{key}_KeHoach"] = cells[f"PAKD_{key}_TangGiam"] = ""
        cells.update({"PAKD_CoSo": "", "PAKD_ROS": "", "PAKD_TangTruong": "", "Lech_ROS": "", "Lech_TangTruong": ""})
        return cells

    def change(plan_value: float | None, actual: float | None) -> str:
        return fm.signed_pct(plan_value / actual - 1) if plan_value is not None and actual else "—"

    revenue, cogs, profit = plan.get("plan_revenue"), plan.get("plan_cogs"), plan.get("plan_profit_after_tax")
    actual_cogs = abs(fig["cogs"]) if fig.get("cogs") is not None else None
    cells.update({
        "_has_plan": "1",
        "PAKD_NamKeHoach": str(plan.get("plan_year") or ""),
        "PAKD_DTT_KeHoach": fm.fmt(revenue), "PAKD_DTT_TangGiam": change(revenue, fig.get("net_revenue")),
        "PAKD_GV_KeHoach": fm.fmt(abs(cogs) if cogs is not None else None),
        "PAKD_GV_TangGiam": change(abs(cogs) if cogs is not None else None, actual_cogs),
        "PAKD_LNST_KeHoach": fm.fmt(profit), "PAKD_LNST_TangGiam": change(profit, fig.get("profit_after_tax")),
        "PAKD_CoSo": " ".join(str(plan.get("basis") or "").split()) or "—",
        "PAKD_ROS": fm.pct(profit / revenue) if profit is not None and revenue else "—",
        "PAKD_TangTruong": change(revenue, fig.get("net_revenue")),
    })
    # [Template 05/11] "Lệch" = theo dự phóng − theo am hiểu ngành TCB (điểm %)
    plan_ros = profit / revenue if profit is not None and revenue else None
    plan_growth = revenue / fig["net_revenue"] - 1 if revenue is not None and fig.get("net_revenue") else None
    for key, mine, sector in (("ROS", plan_ros, (industry or {}).get("ros")),
                              ("TangTruong", plan_growth, (industry or {}).get("growth"))):
        cells[f"Lech_{key}"] = fm.signed_pct(mine - sector) if None not in (mine, sector) else "—"
    # [Template 05/11] Cơ sở dự phóng: tỷ lệ thực hiện DT theo tờ khai thuế năm kế hoạch / DT kế hoạch
    plan_year = plan.get("plan_year")
    vat_year = ((financials.get("vat") or {}).get("by_year") or {}).get(int(plan_year)) \
        if str(plan_year or "").isdigit() else None
    if vat_year and revenue:
        months = vat_year["months"]
        done = (f"Tỷ lệ thực hiện doanh thu theo tờ khai thuế của năm {plan_year} so với kế hoạch năm là: "
                f"{fm.pct(vat_year['revenue'] / revenue)} ({fm.fmt(vat_year['revenue'])} triệu đồng, "
                f"{len(months)} tháng)")
        cells["PAKD_CoSo"] = done + ("<br>" + cells["PAKD_CoSo"] if cells["PAKD_CoSo"] != "—" else "")
    return cells


def income_block(corp: dict[str, Any], income: dict[str, Any]) -> str:
    """"Giá trị nguồn thu doanh nghiệp để đánh giá năng lực trả nợ" (formulas of the BRD)."""

    lines = ["**Giá trị nguồn thu doanh nghiệp để đánh giá năng lực trả nợ**", ""]
    if corp["group"] == "Bad corp":
        lines += ["Không sử dụng nguồn thu doanh nghiệp, không thực hiện đánh giá dự phóng. Cơ sở:"]
        lines += [f"- {r}" for r in corp["bad_reasons"]]
        # [22/12] Instruction: Bad Corp "Không khuyến nghị sử dụng nguồn thu doanh nghiệp" — không in giá trị
        # (bỏ dòng lợi tức tham khảo của 10/12).
        return "\n".join(lines)
    year = income.get("year") or "N-1"
    proj = income.get("projection")
    if proj:
        k = f" × {proj['growth_factor']:g}".replace(".", ",") if proj["growth_factor"] != 1 else ""
        lines += [
            "_Sử dụng phương án kinh doanh (ngành TCB: "
            f"{proj['industry']} — phân khúc {proj.get('segment') or 'SME'}, tăng trưởng ngành {fm.pct(proj['industry_growth'])}, ROS ngành "
            f"{fm.pct(proj['industry_ros'])})_",
            "",
            (f"- Doanh thu dự phóng khả thi = min[DT theo PAKD; max[DT thực tế {proj['plan_year']} theo tờ khai VAT; "
             f"DT {year} × (1 + tăng trưởng ngành{k})]] = min[{fm.fmt(proj['plan_revenue'])}; max["
             f"{fm.fmt(proj['vat_actual'])}; {fm.fmt(proj['revenue_n'])} × (1 + {fm.pct(proj['industry_growth'])}{k})]] = "
             f"**{fm.fmt(proj['feasible_revenue'])}** triệu đồng") if proj.get("vat_actual") else
            (f"- Doanh thu dự phóng khả thi = min[DT theo PAKD; DT {year} × (1 + tăng trưởng ngành{k})] = "
             f"min[{fm.fmt(proj['plan_revenue'])}; {fm.fmt(proj['revenue_n'])} × (1 + "
             f"{fm.pct(proj['industry_growth'])}{k})] = **{fm.fmt(proj['feasible_revenue'])}** triệu đồng"),
            f"- Tỷ suất lợi nhuận dự phóng khả thi = min{{ROS PAKD; max[ROS {year}; ROS ngành]}} = "
            f"min{{{fm.pct(proj['plan_ros'])}; max[{fm.pct(proj['ros_hist'])}; {fm.pct(proj['industry_ros'])}]}} = "
            f"**{fm.pct(proj['feasible_ros'])}**",
            f"- Lợi nhuận dự phóng khả thi = {fm.pct(proj['feasible_ros'])} × {fm.fmt(proj['feasible_revenue'])} = "
            f"**{fm.fmt(proj['lnst'])}** triệu đồng",
        ]
    else:
        lines += [
            f"- LNST hợp lý của doanh nghiệp = LNST {year} − DT tài chính − Thu nhập khác = "
            f"{fm.fmt(income['lnst'])} − {fm.fmt(income['financial_income'] or 0)} − "
            f"{fm.fmt(income['other_income'] or 0)} = **{fm.fmt(income['reasonable_lnst'])}** triệu đồng",
        ]
    lines += [
        f"- LNST sử dụng để trả nghĩa vụ TDH doanh nghiệp = Nghĩa vụ trả gốc TDH hằng năm − Khấu hao trong năm = "
        f"{fm.fmt(income['annual_lt_principal'] or 0)} − {fm.fmt(income['depreciation'] or 0)} → "
        f"**{fm.fmt(income['lnst_for_lt_debt'])}** triệu đồng (không âm)",
        "- Lợi tức / cổ tức tối đa chia được cho KHCN = (LNST hợp lý − LNST trả nợ TDH) × tỷ lệ góp vốn"
        + (f" = ({fm.fmt(income['reasonable_lnst'])} − {fm.fmt(income['lnst_for_lt_debt'])}) × "
           + f"{income['ownership_pct']:g}%".replace(".", ",") + f" = **{fm.fmt(income['value'])}** triệu đồng"
           if income["value"] is not None else ": chưa tính được"),
    ]
    lines += [f"- ⚠ {w}" for w in income.get("warnings") or []]
    if income["missing"]:
        lines.append(f"- Thiếu dữ liệu: {'; '.join(income['missing'])}")
    return "\n".join(lines)


def fill_missing_financial_names(names: set[str], ctx: dict[str, str]) -> None:
    """A financial cell for a year with no statement is "—", not a question for the LLM."""

    for name in names:
        if name not in ctx and FINANCIAL_NAME.match(name):
            ctx[name] = "—"


# --------------------------------------------------------------------------- #
# "Hiển thị khi …" rules, applied to the rendered report
# --------------------------------------------------------------------------- #
_PAKD_TABLE = re.compile(r'<table class="pakd">.*?</table>\n?', re.S)
_NO_PAKD = re.compile(r'<p class="no-pakd">.*?</p>\n?', re.S)
_EMPTY = ("", "—", "-", "không có", "không có thông tin", "chưa có thông tin", "chưa có thông tin trong hồ sơ")


def is_empty(value: Any) -> bool:
    text = str(value or "").strip().rstrip(".").lower()
    return text in _EMPTY or text.startswith(("chưa có thông tin", "không có thông tin"))


# [Sửa 29/10] Topics of the source-mismatch warnings of 1b (unaccented). A 2b warning line on the
# same topic that also says "không khớp / ≠ / khác" is a repeat → dropped.
MISMATCH_TOPICS = ("ten doanh nghiep", "ma so thue", "mst", "dia chi", "ngay thanh lap", "nguoi dai dien")
MISMATCH_WORDS = ("khong khop", "khac nhau", "ghi khac")


def drop_repeated_warnings(hdkd: str, legal: str) -> str:
    """[Sửa 29/10] Cảnh báo HĐKD (2b) without the source mismatches already listed in 1b."""

    def mismatch_topics(text: str) -> set[str]:
        plain = normalize_text(text)                   # drops accents and "≠"
        if "≠" not in text and not any(w in plain for w in MISMATCH_WORDS):
            return set()
        return {t for t in MISMATCH_TOPICS if f" {t} " in f" {plain} "}

    shown = set().union(*(mismatch_topics(line) for line in str(legal or "").splitlines()))
    if not shown or not hdkd:
        return hdkd
    kept = [line for line in re.split(r"<br>|\n", hdkd) if line.strip() and not (mismatch_topics(line) & shown)]
    return "<br>".join(kept) or "—"


def apply_output_conditions(markdown: str, ctx: dict[str, str]) -> str:
    """[BRD 29/10]
    - No business plan → hide the "Dự phóng kinh doanh" tables, show "Khách hàng không cung cấp PAKD".
    - No factory / warehouse address → drop that line of "Địa chỉ" (instead of "không có thông tin").
    - No business-activity warning → drop the "Cảnh báo HĐKD" line.
    """

    markdown = _NO_PAKD.sub("", markdown) if ctx.get("_has_plan") else _PAKD_TABLE.sub("", markdown)
    markdown = markdown.replace("kinh doanh  (nếu có)", "kinh doanh (nếu có)")     # no plan year
    for name, label in (("NhaXuong", "Nhà xưởng"), ("KhoHang", "Kho hàng")):
        if is_empty(ctx.get(name)):
            markdown = re.sub(r"<br>- " + label + r": [^\n]*?(?=<br>| \||$)", "", markdown, count=1,
                              flags=re.M)
    if is_empty(ctx.get("NhanXetHDKD")):
        markdown = re.sub(r"^\*\*Cảnh báo HĐKD:\*\*.*\n?", "", markdown, count=1, flags=re.M)
    return markdown
