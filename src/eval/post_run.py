"""[01/12] Eval sau khi chạy (post-run): kiểm tra báo cáo final_response_<case>.md của một case.

Notebook ``eval_post_run.ipynb``:

    from src.eval.post_run import evaluate_run
    checks = evaluate_run(run_dir)        # run_dir = OUTPUT_DIR/<case>_<giờ>/ (thư mục kết quả của case)

Ba nhóm kiểm tra, mỗi dòng một kết quả ĐẠT / LỆCH / CẢNH BÁO:

A. Báo cáo ↔ hồ sơ gốc (OCR): MST, tên DN, NĐDPL, thành viên, tỷ lệ góp vốn, từng số liệu tài chính
   dùng trong báo cáo có thật trong chữ OCR (``ocr/<file>.txt``) của hồ sơ nguồn không.
B. Báo cáo ↔ dữ liệu đã tính: số in trên bảng 3a / 3b có đúng bằng số trong ``corp_income.json``.
C. Tính lại theo Instruction (code RIÊNG, không gọi hàm tính của pipeline): % tỷ trọng, HSTT, tăng/giảm,
   ROS, chất lượng lợi nhuận, Tổng TS = Tổng NV, nhóm tài chính, nhóm DN, đề xuất, giá trị nguồn thu.
D. Ô LLM viết: ô bị bỏ trống, lỗi writer, số liệu LLM đưa vào đề xuất không có ở phần code tính.

LỆCH = sai chắc chắn (cần sửa). CẢNH BÁO = cần người xem (vd số do code tự suy, OCR không thấy số
có thể do scan mờ). Ngưỡng Instruction viết lại ở đầu file — Instruction đổi thì sửa ở đây.
"""

from __future__ import annotations

import calendar
import json
import re
import unicodedata
from datetime import date, datetime
from pathlib import Path
from typing import Any

PASS, FAIL, WARN = "ĐẠT", "LỆCH", "CẢNH BÁO"

# ---- Ngưỡng theo Instruction (corp-income-guidance.md) — viết lại, không import từ pipeline ----
CURRENT_RATIO_BANDS = ((1.0, "rủi ro mất khả năng thanh toán"), (3.0, "mức an toàn"),
                       (float("inf"), "chưa hiệu quả"))                       # < 1; 1–3; > 3
EARNINGS_QUALITY_BANDS = ((0.25, "tốt"), (0.50, "trung bình"), (float("inf"), "kém"))
SHARE_SHOWN = 0.20               # 3a: khoản mục ≥ 20% tổng TS
GOOD_FINANCE_MIN_GROWTH = 0.0    # Good finance: biến động DT > 0%, ROS > 0, HSTT ≥ 1
UNITS = {"dong": 1, "nghin dong": 1e3, "trieu dong": 1e6, "ty dong": 1e9}
TOL_PCT = 0.0011                 # 0,1 điểm % (số in làm tròn 1 chữ số thập phân)
TOL_RATIO = 0.0051               # HSTT in 2 chữ số thập phân
TOL_MILLION = 1.0                # số in theo triệu đồng, làm tròn

LABEL_FIELD = {                  # nhãn dòng trên bảng 3a / 3b → trường trong corp_income.json
    "Tổng tài sản": "total_assets", "Tài sản ngắn hạn": "current_assets", "Tài sản dài hạn": "non_current_assets",
    "Tiền và tương đương tiền": "cash", "Đầu tư tài chính ngắn hạn": "short_term_investments",
    "Phải thu & trả trước": "receivables", "Hàng tồn kho": "inventory", "Tài sản ngắn hạn khác": "other_assets",
    "TSCĐ ròng": "fixed_assets", "Doanh thu thuần": "net_revenue", "LNST": "profit_after_tax",
}
OCR_FIELDS = ("total_assets", "current_assets", "non_current_assets", "cash", "receivables", "inventory",
              "fixed_assets", "total_liabilities", "current_liabilities", "equity", "total_capital",
              "net_revenue", "gross_profit", "financial_income", "other_income", "other_profit",
              "profit_before_tax", "profit_after_tax", "depreciation")


# --------------------------------------------------------------------------- #
# Đọc thư mục kết quả
# --------------------------------------------------------------------------- #
def _json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8")) if path.is_file() else {}


def load_run(run_dir: Path) -> dict[str, Any]:
    run_dir = Path(run_dir)
    reports = sorted(run_dir.glob("final_response*.md"))
    if not reports:
        raise FileNotFoundError(f"Không có final_response*.md trong {run_dir}")
    ocr_dir = run_dir / "ocr"
    passes = ("legal_basic", "shareholders", "legal_rep", "liabilities", "financial", "vat", "cic", "plan",
              "business_model")
    return {
        "extractions": {p: _json(run_dir / f"{p}_extraction.json") or {} for p in passes},
        "dir": run_dir, "md": reports[0].read_text(encoding="utf-8"), "report": reports[0].name,
        "corp": _json(run_dir / "corp_income.json") or {},
        "fin_ext": _json(run_dir / "financial_extraction.json") or {},
        "legal_ext": _json(run_dir / "legal_basic_extraction.json") or {},
        "ocr": {p.name.removesuffix(".txt"): p.read_text(encoding="utf-8", errors="replace")
                for p in sorted(ocr_dir.glob("*.txt"))} if ocr_dir.is_dir() else {},
    }


# --------------------------------------------------------------------------- #
# Đọc số / chữ
# --------------------------------------------------------------------------- #
def _plain(text: str) -> str:
    """Bỏ dấu, chữ thường, chỉ giữ chữ + số (so tên với chữ OCR)."""

    text = unicodedata.normalize("NFD", str(text)).replace("đ", "d").replace("Đ", "D")
    text = "".join(c for c in text if unicodedata.category(c) != "Mn").lower()
    return " ".join(re.findall(r"[a-z0-9]+", text))


def vn_number(text: str) -> float | None:
    """'45.000' → 45000; '1,40' → 1.4; '-30,0%' → -0.3; '—' → None."""

    text = re.sub(r"<[^>]+>", "", str(text)).strip()
    match = re.search(r"-?\d[\d.]*(?:,\d+)?", text)
    if not match:
        return None
    value = float(match.group(0).replace(".", "").replace(",", "."))
    return value / 100 if "%" in text[match.end():match.end() + 2] else value


def _ocr_numbers(text: str) -> set[str]:
    """Mọi số trong chữ OCR, dạng chỉ còn chữ số ("1.234.567" / "1,234,567" / "1 234 567" → "1234567").

    Khoảng trắng chỉ được coi là dấu nghìn khi theo sau đúng 3 chữ số ("1 234 567"); số cách nhau trên
    cùng một dòng ("100 30.000 28.000") vẫn là các số riêng.
    """

    plain = {re.sub(r"\D", "", m) for m in re.findall(r"\d[\d.,]*\d|\d", text)}
    spaced = {re.sub(r"\D", "", m) for m in re.findall(r"(?<![\d.,])\d{1,3}(?: \d{3})+(?![\d.,])", text)}
    return plain | spaced


def _printed_forms(value: float) -> set[str]:
    value = abs(value)
    forms = {str(int(round(value)))}
    for decimals in (1, 2):
        forms.add(f"{value:.{decimals}f}".replace(".", "").lstrip("0") or "0")
    return forms


def _m(value: float) -> str:
    """đồng → '45.000' (triệu đồng, kiểu Việt Nam)."""

    return f"{value / 1e6:,.0f}".replace(",", ".")


def _p(value: float) -> str:
    return f"{value * 100:.1f}%".replace(".", ",")


def _r(value: float) -> str:
    return f"{value:.2f}".replace(".", ",")


def _cell(text: str) -> str:
    return re.sub(r"<[^>]+>", " ", text).replace("&lt;", "<").replace("&gt;", ">").strip()


def md_kv(md: str) -> dict[str, str]:
    """Bảng 2 cột "| Nội dung | Thông tin |" → {nhãn: giá trị} (lần xuất hiện đầu tiên)."""

    out: dict[str, str] = {}
    for line in md.splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")] if line.startswith("|") else []
        if len(cells) == 2 and not set(cells[0]) <= {"-", ":"}:
            out.setdefault(cells[0], cells[1])
    return out


def md_rows(md: str, header_with: str) -> tuple[list[str], list[list[str]]]:
    """Bảng HTML đầu tiên có tiêu đề chứa ``header_with`` → (tiêu đề, các dòng)."""

    for table in re.findall(r"<table[^>]*>(.*?)</table>", md, flags=re.S):
        rows = [[_cell(c) for c in re.findall(r"<t[hd][^>]*>(.*?)</t[hd]>", tr, flags=re.S)]
                for tr in re.findall(r"<tr>(.*?)</tr>", table, flags=re.S)]
        if rows and header_with in " ".join(rows[0]):
            return rows[0], rows[1:]
    return [], []


def md_table_rows(md: str, first_header: str) -> list[list[str]]:
    """Bảng markdown có cột đầu ``first_header`` → các dòng (bỏ tiêu đề và dòng ---)."""

    lines = md.splitlines()
    for i, line in enumerate(lines):
        if line.startswith("|") and first_header in line:
            rows = []
            for row in lines[i + 2:]:
                if not row.startswith("|"):
                    break
                rows.append([c.strip() for c in row.strip().strip("|").split("|")])
            return rows
    return []


def section(md: str, start: str, end: str) -> str:
    i = md.find(start)
    if i < 0:
        return ""
    j = md.find(end, i + len(start))
    return md[i:j if j > 0 else None]


# --------------------------------------------------------------------------- #
# Kiểm tra
# --------------------------------------------------------------------------- #
def _row(group: str, check: str, result: str, report: Any = "", expected: Any = "", detail: str = "") -> dict:
    return {"nhom": group, "kiem_tra": check, "ket_qua": result, "bao_cao": str(report),
            "doi_chieu": str(expected), "chi_tiet": detail}


def _files_with(run: dict, needle: str) -> list[str]:
    target = _plain(needle)
    return [name for name, text in run["ocr"].items() if target and target in _plain(text)]


def check_ocr_legal(run: dict) -> list[dict]:
    """A. Thông tin pháp lý in trên báo cáo có trong chữ OCR của ít nhất một hồ sơ."""

    G, out, kv = "A. Báo cáo ↔ hồ sơ gốc (OCR)", [], md_kv(run["md"])
    mst = re.sub(r"\D", "", kv.get("Mã số thuế", ""))
    if mst:
        pattern = r"[\s.\-]?".join(mst)
        files = [n for n, t in run["ocr"].items() if re.search(pattern, t)]
        out.append(_row(G, "Mã số thuế (1a)", PASS if files else FAIL, mst, ", ".join(files) or "không file nào",
                        "" if files else "MST trên báo cáo không có trong chữ OCR của hồ sơ nào"))
    for label in ("Tên doanh nghiệp", "Người đại diện theo PL"):
        for value in filter(None, (v.strip() for v in re.split(r",|<br>", kv.get(label, "")))):
            if value in ("—", "-") or value.startswith("Chưa"):
                continue
            files = _files_with(run, value)
            out.append(_row(G, f"{label}", PASS if files else FAIL, value, ", ".join(files) or "không file nào",
                            "" if files else "Không thấy trong chữ OCR (kiểm tra OCR hoặc LLM chép sai)"))
    for cells in md_table_rows(run["md"], "Tên thành viên góp vốn"):
        name = cells[0].replace("(*)", "").strip()
        files = _files_with(run, name)
        out.append(_row(G, "Thành viên / ban lãnh đạo (1b)", PASS if files else FAIL, name,
                        ", ".join(files) or "không file nào"))
        pct = cells[1] if len(cells) > 1 else ""
        number = vn_number(pct)
        if number not in (None, 0, 100):
            text = f"{number:g}".replace(".", ",")
            regex = rf"(?<![\d.,]){re.escape(text)}(?:[.,]0+)?\s*%"
            found = [n for n, t in run["ocr"].items() if re.search(regex, t)]
            out.append(_row(G, f"Tỷ lệ góp vốn {name}", PASS if found else WARN, pct, ", ".join(found) or "—",
                            "" if found else "Không thấy '<số>%' trong OCR — có thể bảng không in ký hiệu %"))
    return out


def check_ocr_financials(run: dict) -> list[dict]:
    """A. Mỗi số tài chính dùng trong báo cáo có trong chữ OCR của đúng file BCTC nguồn."""

    G, out = "A. Báo cáo ↔ hồ sơ gốc (OCR)", []
    for year, fig in sorted(((run["corp"].get("financials") or {}).get("years") or {}).items()):
        derived, sources = set(fig.get("_derived") or []), fig.get("_source") or {}
        for field in OCR_FIELDS:
            value = fig.get(field)
            if not isinstance(value, (int, float)):
                continue
            label = f"{field} năm {year}"
            if field in derived:
                out.append(_row(G, label, WARN, f"{_m(value)} triệu", "không có trên BCTC",
                                "Số do code tự suy (luật TT133) — không đối chiếu được với OCR"))
                continue
            source = sources.get(field, "")
            text = run["ocr"].get(source)
            if text is None:
                out.append(_row(G, label, WARN, f"{_m(value)} triệu", source or "—", "Không có file OCR của hồ sơ nguồn"))
                continue
            numbers = _ocr_numbers(text)
            unit = (run["fin_ext"].get(source) or {}).get("printed_unit")
            stated = UNITS.get(unit) if unit else None
            # other units only when the printed number is long enough not to match by chance (≥ 4 chữ số)
            hits = [u for u, m in UNITS.items() if (UNITS[u] == stated or len(str(int(abs(value) / m))) >= 4)
                    and _printed_forms(value / m) & numbers]
            if stated and any(UNITS[u] == stated for u in hits):
                out.append(_row(G, label, PASS, f"{value / stated:,.0f} ({unit})".replace(",", "."), source))
            elif hits:
                out.append(_row(G, label, WARN if stated else PASS, f"{value / UNITS[hits[0]]:,.0f} ({hits[0]})".replace(",", "."),
                                source, "" if not stated else f"Khớp ở đơn vị {hits[0]}, BCTC ghi {unit} — kiểm tra đơn vị"))
            else:
                out.append(_row(G, label, FAIL, f"{_m(value)} triệu", source,
                                "Không thấy số này trong chữ OCR của file nguồn (OCR đọc sai hoặc LLM chép sai)"))
    return out


def _fig(run: dict, year: str, field: str) -> float | None:
    fig = (((run["corp"].get("financials") or {}).get("years") or {}).get(year) or {})
    if field == "_other_long_term":
        nca, fixed = fig.get("non_current_assets"), fig.get("fixed_assets")
        return nca - fixed if None not in (nca, fixed) else None
    return fig.get(field)


def check_tables(run: dict) -> list[dict]:
    """B. Số trên bảng 3a / 3b = corp_income.json; C. % tỷ trọng, HSTT, tăng/giảm, ROS tính lại."""

    out, B, C = [], "B. Báo cáo ↔ dữ liệu đã tính", "C. Tính lại theo Instruction"
    header, rows = md_rows(run["md"], "% Tỷ trọng")
    years = [h for h in header if re.fullmatch(r"\d{4}", h)]
    for cells in rows:
        label = cells[0]
        if label == "Hệ số TT hiện hành":
            for i, year in enumerate(years):
                shown = vn_number(cells[1 + 2 * i])
                ca, cl = _fig(run, year, "current_assets"), _fig(run, year, "current_liabilities")
                if ca is None or not cl:
                    out.append(_row(C, f"HSTT {year} = TSNH / Nợ NH", PASS if shown is None else FAIL, cells[1 + 2 * i],
                                    "không tính được", "Thiếu TSNH hoặc Nợ NH" if shown is None else "Báo cáo có số dù thiếu đầu vào"))
                    continue
                expected = ca / cl
                derived = {"current_assets", "current_liabilities"} & set(
                    ((run["corp"]["financials"]["years"].get(year) or {}).get("_derived") or []))
                ok = shown is not None and abs(shown - expected) <= TOL_RATIO
                out.append(_row(C, f"HSTT {year} = TSNH / Nợ NH", (WARN if derived else PASS) if ok else FAIL,
                                cells[1 + 2 * i], f"{_m(ca)} / {_m(cl)} = {_r(expected)}",
                                f"Tính từ số code tự suy: {', '.join(sorted(derived))}" if derived else ""))
            continue
        field = LABEL_FIELD.get(label, "_other_long_term" if label == "Tài sản dài hạn khác" else None)
        if not field:
            continue
        for i, year in enumerate(years):
            value, total = _fig(run, year, field), _fig(run, year, "total_assets")
            shown, shown_pct = vn_number(cells[1 + 2 * i]), vn_number(cells[2 + 2 * i])
            if value is None:
                continue
            ok = shown is not None and abs(shown - value / 1e6) <= TOL_MILLION
            out.append(_row(B, f"3a {label} {year}", PASS if ok else FAIL, cells[1 + 2 * i], _m(value)))
            if total:
                expected = value / total
                ok = shown_pct is not None and abs(shown_pct - expected) <= TOL_PCT
                out.append(_row(C, f"3a % tỷ trọng {label} {year} = {label} / Tổng TS",
                                PASS if ok else FAIL, cells[2 + 2 * i], _p(expected)))
    # 3b
    header, rows = md_rows(run["md"], "Tăng/giảm")
    years = [h for h in header if re.fullmatch(r"\d{4}", h)]
    if len(years) == 2:
        y0, y1 = years
        for cells in rows:
            label = cells[0]
            if label in ("Doanh thu thuần", "LNST"):
                field = LABEL_FIELD[label]
                a, b = _fig(run, y0, field), _fig(run, y1, field)
                for year, value, shown in ((y0, a, cells[1]), (y1, b, cells[2])):
                    if value is not None:
                        ok = vn_number(shown) is not None and abs(vn_number(shown) - value / 1e6) <= TOL_MILLION
                        out.append(_row(B, f"3b {label} {year}", PASS if ok else FAIL, shown, _m(value)))
                if a and b is not None:
                    expected, shown = b / a - 1, vn_number(cells[3])
                    ok = shown is not None and abs(shown - expected) <= TOL_PCT
                    out.append(_row(C, f"3b Tăng/giảm {label} = {y1} / {y0} − 1", PASS if ok else FAIL,
                                    cells[3], _p(expected)))
            if label.startswith("LN sau thuế / DTT"):
                for year, shown in ((y0, cells[1]), (y1, cells[2])):
                    lnst, dtt = _fig(run, year, "profit_after_tax"), _fig(run, year, "net_revenue")
                    if lnst is not None and dtt:
                        ok = vn_number(shown) is not None and abs(vn_number(shown) - lnst / dtt) <= TOL_PCT
                        out.append(_row(C, f"3b ROS {year} = LNST / DTT", PASS if ok else FAIL, shown,
                                        _p(lnst / dtt)))
    return out


def _band(value: float, bands) -> str:
    return next(text for limit, text in bands if value < limit or (limit == 3.0 and value <= 3.0))


def check_remarks(run: dict) -> list[dict]:
    """C. Nhận xét 3a (HSTT) và 3b (chất lượng lợi nhuận) đúng mức theo Instruction; Tổng TS = Tổng NV."""

    G, out, md = "C. Tính lại theo Instruction", [], run["md"]
    fin = run["corp"].get("financials") or {}
    year = fin.get("latest_year")
    if not year:
        return out
    ca, cl = _fig(run, year, "current_assets"), _fig(run, year, "current_liabilities")
    if ca is not None and cl:
        band = _band(ca / cl, CURRENT_RATIO_BANDS)
        found = re.search(rf"Hệ số thanh toán hiện hành năm {year}[^\n<]*", md)
        ok = bool(found) and band in found.group(0)
        out.append(_row(G, f"Nhận xét HSTT {year}: < 1 rủi ro; 1–3 an toàn; > 3 chưa hiệu quả", PASS if ok else FAIL,
                        found.group(0) if found else "không có nhận xét", f"{_r(ca / cl)} → '{band}'"))
    op, fi, lntt = (_fig(run, year, f) for f in ("other_profit", "financial_income", "profit_before_tax"))
    found = re.search(rf"Chất lượng lợi nhuận năm {year}[^\n<]*", md)
    if lntt and (op is not None or fi is not None):
        ratio = ((op or 0) + (fi or 0)) / lntt
        if ratio < 0:
            out.append(_row(G, "Chất lượng LN < 0 → không nhận xét", FAIL if found else PASS,
                            found.group(0) if found else "không có nhận xét", _p(ratio)))
        else:
            band = _band(ratio, EARNINGS_QUALITY_BANDS)
            ok = bool(found) and f"Chất lượng lợi nhuận {band}" in found.group(0)
            out.append(_row(G, "Chất lượng LN = (LN khác + DT TC) / LNTT: < 25% tốt; 25–< 50% TB; ≥ 50% kém",
                            PASS if ok else FAIL, found.group(0) if found else "không có nhận xét",
                            f"{_p(ratio)} → '{band}'"))
    for y in sorted(fin.get("years") or {}):
        ta, tc = _fig(run, y, "total_assets"), _fig(run, y, "total_capital")
        if ta is not None and tc is not None and abs(ta - tc) > max(1e6, 0.001 * ta):
            warned = "Tổng nguồn vốn" in md or "Tổng NV" in md
            out.append(_row(G, f"Tổng TS = Tổng NV năm {y}", PASS if warned else FAIL, f"{_m(ta)} ≠ {_m(tc)}",
                            "phải có cảnh báo bất thường", "" if warned else "BCTC lệch nhưng báo cáo không cảnh báo"))
    return out


def _parse_date(text: Any) -> date | None:
    for fmt in ("%d/%m/%Y", "%m/%Y", "%Y"):
        try:
            return datetime.strptime(str(text).strip(), fmt).date()
        except ValueError:
            continue
    return None


def check_groups(run: dict) -> list[dict]:
    """C. Nhóm tài chính, nhóm DN (Instruction 17/11), đề xuất 5b, giá trị nguồn thu — tính lại."""

    G, out, corp = "C. Tính lại theo Instruction", [], run["corp"]
    fin, cic, group = corp.get("financials") or {}, corp.get("cic") or {}, corp.get("corp_group") or {}
    year = fin.get("latest_year")
    # Nhóm tài chính
    if year:
        r = (fin.get("ratios") or {}).get(year) or {}
        dtt, prev = _fig(run, year, "net_revenue"), _fig(run, str(int(year) - 1), "net_revenue")
        lnst, ca, cl = _fig(run, year, "profit_after_tax"), _fig(run, year, "current_assets"), _fig(run, year, "current_liabilities")
        growth = dtt / prev - 1 if dtt is not None and prev else r.get("revenue_growth")
        good = (growth is not None and growth > GOOD_FINANCE_MIN_GROWTH and lnst is not None and dtt
                and lnst / dtt > 0 and ca is not None and cl and ca / cl >= 1)
        expected = "Bad finance" if fin.get("material_warnings") else ("Good finance" if good else "Normal finance")
        out.append(_row(G, "Nhóm tài chính (Bad: bất thường trọng yếu; Good: DT tăng > 0%, ROS > 0, HSTT ≥ 1)",
                        PASS if fin.get("group") == expected else FAIL, fin.get("group"), expected))
    # Nhóm DN
    codes = {f.get("code") for item in (corp.get("items") or {}).values() for f in item.get("findings") or []}
    reasons = []
    if codes & {"status_not_active", "site_not_operating"}:
        reasons.append("DN không hoạt động")
    if "tax_code_mismatch" in codes:
        reasons.append("MST không đồng nhất")
    # [02/12] ngày đầy đủ được ưu tiên; ngày chỉ ghi năm / tháng chỉ thắng khi cả giai đoạn sớm hơn
    texts = [str(v.get("establishment_date") or "") for v in run["legal_ext"].values() if isinstance(v, dict)]
    full = [d for d in (_parse_date(x) for x in texts if re.fullmatch(r"\s*\d{1,2}/\d{1,2}/\d{4}\s*", x)) if d]
    partial = [(d, x) for x in texts if not re.fullmatch(r"\s*\d{1,2}/\d{1,2}/\d{4}\s*", x)
               for d in [_parse_date(x)] if d]
    founded = min(full) if full else None
    for d, x in sorted(partial):
        end = (date(d.year, 12, 31) if re.fullmatch(r"\s*\d{4}\s*", x)
               else date(d.year, d.month, calendar.monthrange(d.year, d.month)[1]))
        if founded is None or end < founded:
            founded = d
            break
    as_of = _parse_date((corp.get("meta") or {}).get("as_of")) or date.today()
    if founded and (as_of - founded).days < 365:
        reasons.append("thành lập < 12 tháng")
    if fin.get("group") == "Bad finance":
        reasons.append("Bad finance")
    if cic.get("group") == "Bad bureau" or cic.get("bad_debt") or cic.get("special_mention"):
        reasons.append("Bad bureau")
    expected = ("Bad corp" if reasons else
                "Good corp" if fin.get("group") == "Good finance" and cic.get("group") == "Good bureau" else "Normal corp")
    out.append(_row(G, "Nhóm DN (Bad ≥ 1 tiêu chí; Good = Good finance + Good bureau + không Bad)",
                    PASS if group.get("group") == expected else FAIL, group.get("group"),
                    expected + (f" ({'; '.join(reasons)})" if reasons else "")))
    # Đề xuất 5b
    text = section(run["md"], "#### b. Đề xuất", "**Giá trị nguồn thu")
    decision = ("Không sử dụng" if re.search(r"Đề xuất:?\**\s*Không sử dụng", text) else
                "Sử dụng có điều kiện" if re.search(r"Đề xuất:?\**\s*Sử dụng có điều kiện", text) else
                "Sử dụng" if re.search(r"Đề xuất:?\**\s*Sử dụng", text) else "")
    allowed = {"Bad corp": {"Không sử dụng"}, "Normal corp": {"Sử dụng có điều kiện"},
               "Good corp": {"Sử dụng"}}.get(group.get("group"), set())          # [22/12] Good → Sử dụng
    if not decision:
        out.append(_row(G, "Đề xuất 5b theo nhóm DN", WARN, "không đọc được câu 'Đề xuất: …'", ", ".join(allowed),
                        "Ô LLM trống hoặc sai khung"))
    else:
        result = PASS if decision in allowed else (WARN if decision == "Không sử dụng" else FAIL)
        out.append(_row(G, "Đề xuất 5b theo nhóm DN (Bad → Không SD; Normal → tối đa có điều kiện)", result,
                        decision, f"{group.get('group')}: {' / '.join(sorted(allowed))}",
                        "LLM tự hạ quyết định — xem credit_assessment.rui_ro" if result == WARN else ""))
    # Giá trị nguồn thu
    income = corp.get("income_estimate") or {}
    if income:                                   # [10/12] Bad corp also shows the reference value
        if income.get("method") == "lich_su":
            reasonable = (income.get("lnst") or 0) - (income.get("financial_income") or 0) - (income.get("other_income") or 0)
            ok = income.get("reasonable_lnst") is not None and abs(reasonable - income["reasonable_lnst"]) < 1
            out.append(_row(G, "LNST hợp lý = LNST − DT tài chính − Thu nhập khác", PASS if ok else FAIL,
                            _m(income.get("reasonable_lnst") or 0), _m(reasonable)))
            if income.get("lnst") is not None and _fig(run, income.get("year"), "profit_after_tax") != income["lnst"]:
                out.append(_row(G, "LNST dùng tính = LNST năm N-1 trên BCTC", FAIL, income["lnst"],
                                _fig(run, income.get("year"), "profit_after_tax")))
        else:
            reasonable = income.get("reasonable_lnst") or 0
        principal, dep = income.get("annual_lt_principal"), income.get("depreciation")
        lt = 0.0 if principal is None or dep is None else max(0.0, principal - dep)
        out.append(_row(G, "LNST trả nợ TDH = gốc TDH − khấu hao (0 nếu thiếu một trong hai)",
                        PASS if abs(lt - (income.get("lnst_for_lt_debt") or 0)) < 1 else FAIL,
                        _m(income.get("lnst_for_lt_debt") or 0), _m(lt)))
        pct = income.get("ownership_pct")
        borrower = [c for c in md_table_rows(run["md"], "Tên thành viên góp vốn") if "(*)" in c[0]]
        shown_pct = vn_number(borrower[0][1]) if borrower else None
        if pct is not None and shown_pct is not None and abs(pct - shown_pct) > 0.01:
            out.append(_row(G, "Tỷ lệ góp vốn dùng tính = tỷ lệ của người vay (*) ở 1b", FAIL, pct, shown_pct))
        if pct is not None:
            value = (reasonable - lt) * pct / 100
            match = re.findall(r"tỷ lệ góp vốn[^\n]*= \*\*([\d.]+)\*\* triệu", run["md"])
            shown = vn_number(match[-1]) if match else None
            ok = abs(value - (income.get("value") or 0)) < 1 and shown is not None and abs(shown - value / 1e6) <= TOL_MILLION
            out.append(_row(G, "Giá trị nguồn thu = (LNST hợp lý − LNST trả nợ TDH) × tỷ lệ góp vốn",
                            PASS if ok else FAIL, match[-1] if match else _m(income.get("value") or 0), f"{_m(value)} triệu"))
    return out


def check_llm_cells(run: dict) -> list[dict]:
    """D. Ô LLM viết: lỗi writer, ô trống, số liệu trong đề xuất phải có ở phần code tính."""

    G, out, md, meta = "D. Ô LLM viết", [], run["md"], run["corp"].get("meta") or {}
    if meta.get("writer_error"):
        out.append(_row(G, "Lỗi khi LLM viết / nhận định", WARN, meta["writer_error"][:300]))
    kv = md_kv(md)
    for label in ("Sản phẩm/ dịch vụ", "Địa chỉ"):
        value = kv.get(label, "")
        empty = not value or "Chưa có thông tin" in value
        out.append(_row(G, f"Ô '{label}' có nội dung", WARN if empty else PASS, value[:120]))
    proposal = section(md, "#### b. Đề xuất", "**Giá trị nguồn thu")
    rest = md.replace(proposal, "")
    for token in sorted(set(re.findall(r"\d[\d.]*,\d+%?|\d{1,3}(?:\.\d{3})+|\d+%", proposal))):
        out.append(_row(G, "Số trong đề xuất có ở phần code tính", PASS if token in rest else WARN, token, "",
                        "" if token in rest else "Số chỉ có trong đoạn LLM viết — kiểm tra LLM có tự tính / bịa số"))
    return out


def evaluate_run(run_dir: Path) -> list[dict]:
    """Mọi kiểm tra của một case; cũng ghi ``eval_<báo cáo>.csv`` vào thư mục kết quả."""

    import csv

    run = load_run(run_dir)
    rows: list[dict] = []
    for check in (check_ocr_legal, check_ocr_financials, check_tables, check_remarks, check_groups, check_llm_cells):
        try:
            rows += check(run)
        except Exception as exc:  # noqa: BLE001 — one broken check must not hide the others
            rows.append(_row("Lỗi eval", check.__name__, WARN, "", "", f"{type(exc).__name__}: {exc}"))
    path = run["dir"] / f"eval_{run['report'].removesuffix('.md')}.csv"
    with path.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(_row("", "", "").keys()))
        writer.writeheader()
        writer.writerows(rows)
    return rows


def coverage_run(run_dir: Path) -> tuple[list[dict], dict[str, Any]]:
    """[01/12] Độ phủ thông tin (src/eval/coverage.py); ghi ``coverage_<báo cáo>.csv`` vào thư mục kết quả."""

    import csv

    from src.eval.coverage import coverage

    run = load_run(run_dir)
    rows, summary = coverage(run, run["extractions"])
    path = run["dir"] / f"coverage_{run['report'].removesuffix('.md')}.csv"
    with path.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0].keys()) if rows else ["muc"])
        writer.writeheader()
        writer.writerows(rows)
    return rows, summary


def latest_run_dir(output_dir: Path, case_id: str) -> Path | None:
    """Thư mục kết quả MỚI NHẤT của case (OUTPUT_DIR/<case>_<yyyymmdd_hhmmss>/)."""

    dirs = [p for p in Path(output_dir).glob(f"{case_id}_*")
            if p.is_dir() and re.fullmatch(rf"{re.escape(case_id)}_\d{{8}}_\d{{6}}", p.name)]
    return max(dirs, key=lambda p: p.name) if dirs else None


def evaluate_cases(case_ids: list[str], output_dir: Path) -> tuple[list[dict], list[dict], list[dict]]:
    """(bảng tổng hợp mỗi case một dòng, mọi dòng kiểm tra, mọi dòng chấm độ phủ) của mọi case."""

    summary, details, covered = [], [], []
    for case_id in case_ids:
        run_dir = latest_run_dir(output_dir, case_id)
        if run_dir is None:
            summary.append({"case": case_id, "loi": f"Không có thư mục kết quả {case_id}_<giờ> trong {output_dir}"})
            continue
        try:
            rows = evaluate_run(run_dir)
            cov_rows, cov = coverage_run(run_dir)
        except Exception as exc:  # noqa: BLE001
            summary.append({"case": case_id, "thu_muc": str(run_dir), "loi": f"{type(exc).__name__}: {exc}"})
            continue
        details += [{"case": case_id, **r} for r in rows]
        covered += [{"case": case_id, **r} for r in cov_rows]
        summary.append({"case": case_id, **cov, "so_kiem_tra": len(rows),
                        PASS: sum(r["ket_qua"] == PASS for r in rows), FAIL: sum(r["ket_qua"] == FAIL for r in rows),
                        WARN: sum(r["ket_qua"] == WARN for r in rows), "thu_muc": str(run_dir)})
    return summary, details, covered
