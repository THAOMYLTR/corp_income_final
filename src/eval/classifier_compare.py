"""[04/12] So sánh độ chính xác và chi phí của các model ở bước PHÂN LOẠI HỒ SƠ.

Notebook ``compare_classifiers.ipynb``:

    labels = load_labels(LABELS_CSV)                     # đáp án đúng do người kiểm tra
    rows = compare_models(models, labels, runs=RUNS)     # mỗi model × mỗi file × mỗi lần chạy
    summary = summarize(rows, labels)

- Đáp án đúng (``LABELS_CSV``): bảng phân loại của ``sort_documents.ipynb`` đã được người kiểm tra
  (``make_label_template`` chép ra cột ``ma_loai_dung`` — sửa chỗ sai, để trống file không chắc).
- Mỗi model phân loại MỌI file bằng ĐÚNG prompt của pipeline (``build_document_classification_prompt``
  — cả danh mục loại hồ sơ, như ``sort_documents``), kể cả file mà từ khóa đã đủ chắc, để đo độ chính
  xác của riêng model. Bảng tổng hợp tách thêm:
  · "file mơ hồ" — file mà từ khóa KHÔNG đủ chắc: chỉ những file này mới thật sự gọi LLM khi chạy;
  · "pipeline" — từ khóa khi đủ chắc, model khi mơ hồ: độ chính xác thật khi dùng model đó.
- Chi phí = token vào × giá vào + token ra × giá ra (giá / 1 triệu token, do người dùng nhập — giá nội bộ
  / Databricks của ngân hàng). Token ra GỒM phần suy nghĩ của model. Không nhập giá → chỉ có số token.
- ``runs`` > 1: chạy lại để đo độ ổn định (model mới không có temperature 0).
"""

from __future__ import annotations

import csv
import json
import os
import re
import time
from pathlib import Path
from typing import Any

from src.agents.documents.document_classification import (build_document_classification_prompt,
                                                          rule_classify_document)
from src.agents.documents.document_matrix import get_type
from src.prompts import system_prompt
from src.utils.rate_limit import call_llm
from src.utils.reading.extractors import extract_document_text_with_method

SAMPLE_CHARS = 2_400                     # same sample as the pipeline (Supervisor._document_sample)
KEYWORD_CONFIDENT = 0.80                 # Config.document_classifier_rule_confidence_threshold


# --------------------------------------------------------------------------- #
# Đáp án đúng
# --------------------------------------------------------------------------- #
def make_label_template(manifest_dir: Path, case_ids: list[str], out_csv: Path) -> Path:
    """Gộp bảng phân loại của sort_documents (MANIFEST_DIR/<case>.csv) thành file đáp án để kiểm tra.

    Cột ``ma_loai_dung`` chép sẵn kết quả máy: người kiểm tra SỬA chỗ sai (mã loại trong
    document_matrix.yaml), XÓA ô nếu không chắc (file đó không được chấm).
    """

    rows = []
    for case_id in case_ids:
        manifest = Path(manifest_dir) / f"{case_id}.csv"
        if not manifest.is_file():
            raise FileNotFoundError(f"Chưa có bảng phân loại {manifest} — chạy sort_documents.ipynb trước")
        with manifest.open(encoding="utf-8-sig", newline="") as handle:
            for r in csv.DictReader(handle):
                rows.append({"case": case_id, "file": Path(r["file_goc"]).name, "file_goc": r["file_goc"],
                             "loai_may": r["ma_loai"], "ma_loai_dung": r["ma_loai"], "ghi_chu": ""})
    Path(out_csv).parent.mkdir(parents=True, exist_ok=True)
    with Path(out_csv).open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=["case", "file", "file_goc", "loai_may", "ma_loai_dung", "ghi_chu"])
        writer.writeheader()
        writer.writerows(rows)
    return Path(out_csv)


def load_labels(labels_csv: Path) -> list[dict[str, str]]:
    """Các file có đáp án hợp lệ (mã loại có trong document_matrix.yaml)."""

    labels, bad = [], []
    with Path(labels_csv).open(encoding="utf-8-sig", newline="") as handle:
        for r in csv.DictReader(handle):
            truth = (r.get("ma_loai_dung") or "").strip()
            if not truth:
                continue
            if get_type(truth) is None:
                bad.append(f"{r.get('case')}/{r.get('file')}: '{truth}'")
                continue
            labels.append({**r, "ma_loai_dung": truth})
    if bad:
        raise ValueError("Mã loại không có trong document_matrix.yaml: " + "; ".join(bad))
    return labels


# --------------------------------------------------------------------------- #
# Gọi model
# --------------------------------------------------------------------------- #
def _sample(text: str, limit: int = SAMPLE_CHARS) -> str:
    if len(text) <= limit:
        return text
    chunk = limit // 3
    middle = max(chunk, (len(text) - chunk) // 2)
    return f"{text[:chunk]}\n...\n{text[middle:middle + chunk]}\n...\n{text[-chunk:]}"


def _text(message: Any) -> str:
    """Chữ trả lời (bỏ khối suy nghĩ / reasoning)."""

    content = getattr(message, "content", message)
    if isinstance(content, list):
        return "".join(b.get("text", "") for b in content if isinstance(b, dict) and b.get("type") == "text")
    return str(content or "")


def _json(text: str) -> dict:
    match = re.search(r"\{.*\}", text, flags=re.S)
    return json.loads(match.group(0)) if match else {}


def _usage(message: Any) -> tuple[int, int]:
    """(token vào, token ra) — token ra gồm cả phần suy nghĩ."""

    usage = getattr(message, "usage_metadata", None) or {}
    if usage:
        return int(usage.get("input_tokens") or 0), int(usage.get("output_tokens") or 0)
    meta = (getattr(message, "response_metadata", None) or {}).get("token_usage") or {}
    return int(meta.get("prompt_tokens") or 0), int(meta.get("completion_tokens") or 0)


def classify_once(llm: Any, filename: str, content: str) -> dict[str, Any]:
    """Một lần phân loại bằng ĐÚNG prompt của pipeline; kèm token và thời gian."""

    from langchain_core.messages import HumanMessage, SystemMessage

    user = system_prompt("document_classification_user").format(
        filename=filename, content_sample=_sample(content) or "No text extracted from the document.")
    messages = [SystemMessage(content=build_document_classification_prompt("")), HumanMessage(content=user)]
    started = time.time()
    try:
        message = call_llm(lambda: llm.invoke(messages))
    except Exception as exc:  # noqa: BLE001 — a failed call is a wrong answer, not a crash
        return {"du_doan": "", "loi": f"{type(exc).__name__}: {str(exc)[:200]}", "token_vao": 0, "token_ra": 0,
                "giay": round(time.time() - started, 2)}
    tokens_in, tokens_out = _usage(message)
    try:
        predicted = str(_json(_text(message)).get("document_type") or "")
        error = "" if not predicted or get_type(predicted) else f"mã loại không có trong matrix: {predicted}"
    except ValueError as exc:
        predicted, error = "", f"không đọc được JSON: {exc}"
    return {"du_doan": predicted if get_type(predicted) else "", "loi": error, "token_vao": tokens_in,
            "token_ra": tokens_out, "giay": round(time.time() - started, 2)}


# --------------------------------------------------------------------------- #
# So sánh
# --------------------------------------------------------------------------- #
def _content(path: str) -> str:
    try:
        return extract_document_text_with_method(path, ocr_timeout_seconds=float(os.getenv("OCR_TIMEOUT_SECONDS") or "120"))[0]
    except Exception:  # noqa: BLE001
        return ""


def compare_models(models: dict[str, dict[str, Any]], labels: list[dict[str, str]], runs: int = 1) -> list[dict]:
    """``models`` = {tên: {"llm": client, "gia_vao": …, "gia_ra": …}} → mỗi model × file × lần chạy một dòng."""

    rows = []
    for number, label in enumerate(labels, start=1):
        name = label["file"]
        print(f"[{number}/{len(labels)}] {label['case']}/{name}")
        content = _content(label["file_goc"])
        rule = rule_classify_document(name, content, "")
        confident = bool(rule["document_type"]) and (rule["confidence"] >= KEYWORD_CONFIDENT
                                                     or rule["routing_unambiguous"] or rule["filename_decisive"])
        for model, spec in models.items():
            for run in range(1, runs + 1):
                result = classify_once(spec["llm"], name, content)
                cost = None
                if spec.get("gia_vao") is not None and spec.get("gia_ra") is not None:
                    cost = (result["token_vao"] * spec["gia_vao"] + result["token_ra"] * spec["gia_ra"]) / 1e6
                truth, predicted = label["ma_loai_dung"], result["du_doan"]
                truth_box = get_type(truth).group_id
                rows.append({
                    "model": model, "lan": run, "case": label["case"], "file": name, "dap_an": truth,
                    "tu_khoa": rule["document_type"], "tu_khoa_du_chac": confident, **result,
                    "dung_loai": predicted == truth,
                    "dung_o": bool(predicted) and get_type(predicted).group_id == truth_box,
                    "pipeline_dung": (rule["document_type"] == truth) if confident else predicted == truth,
                    "chi_phi": cost,
                })
    return rows


def _pct(part: int, whole: int) -> float | None:
    return round(part / whole, 4) if whole else None


def summarize(rows: list[dict], labels: list[dict[str, str]]) -> list[dict[str, Any]]:
    """Mỗi model một dòng: độ chính xác (loại / ô / file mơ hồ / pipeline), độ ổn định, token, chi phí."""

    out = []
    for model in dict.fromkeys(r["model"] for r in rows):
        mine = [r for r in rows if r["model"] == model]
        first = [r for r in mine if r["lan"] == 1]
        vague = [r for r in first if not r["tu_khoa_du_chac"]]
        by_file: dict[tuple, set] = {}
        for r in mine:
            by_file.setdefault((r["case"], r["file"]), set()).add(r["du_doan"])
        calls = len(mine)
        costs = [r["chi_phi"] for r in mine if r["chi_phi"] is not None]
        total_cost = round(sum(costs), 6) if len(costs) == calls and calls else None
        vague_share = len(vague) / len(first) if first else 0
        out.append({
            "model": model, "so_file": len(first), "so_lan_goi": calls,
            "chinh_xac_loai": _pct(sum(r["dung_loai"] for r in first), len(first)),
            "chinh_xac_o_upload": _pct(sum(r["dung_o"] for r in first), len(first)),
            "so_file_mo_ho": len(vague),
            "chinh_xac_file_mo_ho": _pct(sum(r["dung_loai"] for r in vague), len(vague)),
            "chinh_xac_pipeline": _pct(sum(r["pipeline_dung"] for r in first), len(first)),
            "on_dinh_giua_cac_lan": _pct(sum(len(v) == 1 for v in by_file.values()), len(by_file)),
            "so_loi": sum(bool(r["loi"]) for r in mine),
            "token_vao_tb": round(sum(r["token_vao"] for r in mine) / calls) if calls else 0,
            "token_ra_tb": round(sum(r["token_ra"] for r in mine) / calls) if calls else 0,
            "giay_tb": round(sum(r["giay"] for r in mine) / calls, 2) if calls else 0,
            "chi_phi_tong": total_cost,
            "chi_phi_1000_file_moi_file": round(total_cost / calls * 1000, 4) if total_cost is not None else None,
            # Khi chạy thật chỉ file mơ hồ mới gọi LLM:
            "chi_phi_1000_file_pipeline": (round(total_cost / calls * 1000 * vague_share, 4)
                                           if total_cost is not None else None),
        })
    return out
