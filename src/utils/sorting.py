"""[30/11] Xếp hồ sơ thô vào đúng ô upload theo document matrix — chạy TRƯỚC notebook chính.

Notebook ``sort_documents.ipynb``:

    supervisor = Supervisor(config)          # chỉ cần config.document_llm
    summary = sort_cases(supervisor, TESTCASE_IDS, raw_dir=RAW_DIR, cases_dir=CASES_DIR,
                         manifest_dir=MANIFEST_DIR, corrections=CORRECTIONS)

- RAW_DIR/<case>/ chứa hồ sơ chưa xếp (thư mục con tùy ý). Mỗi file được đọc (OCR nếu cần) và phân
  loại bằng ĐÚNG bộ phân loại của pipeline chính (``Supervisor._classify_document``), không giới hạn
  ô: từ khóa trong document_matrix.yaml, LLM chỉ khi hai loại sát điểm.
- File được CHÉP (không di chuyển, không sửa file gốc) sang CASES_DIR/<case>/<ô upload>/. Không nhận
  diện được loại → ô ``ho_so_khac``.
- Bảng phân loại của mỗi case: MANIFEST_DIR/<case>.csv (mở bằng Excel). Cột "can_xem_lai" = Có khi
  không nhận diện được, LLM lỗi, hoặc độ tin cậy < 0,8.
- Sửa chỗ phân loại sai: ``corrections = {"case_1": {"ten_file.pdf": "ho_so_tai_chinh"}}`` (tên ô hoặc
  mã loại hồ sơ trong matrix) rồi chạy lại — các file lần trước đã chép được xóa và chép lại.
- OCR được lưu cache theo nội dung file: notebook chính đọc lại cùng file sẽ dùng cache (đặt
  OCR_CACHE_DIR là một thư mục Volume để cache còn giữa các lần chạy / cluster).
"""

from __future__ import annotations

import csv
import os
import shutil
from pathlib import Path
from typing import Any

from src.agents.documents.document_discovery import box_ids, compute_file_hash, discover_documents
from src.agents.documents.document_matrix import get_type, source_for_type
from src.types import truncate_text
from src.utils.reading.extractors import extract_document_text_with_method

FALLBACK_BOX = "ho_so_khac"
REVIEW_CONFIDENCE = 0.80
MAX_FILES_PER_CASE = 10_000
COLUMNS = ("file_goc", "o_upload", "ma_loai", "loai_ho_so", "nguon", "do_tin_cay", "cach_phan_loai",
           "can_xem_lai", "ly_do", "doc_bang", "file_dich", "ghi_chu")


def _target_box(correction: str) -> tuple[str, str]:
    """(ô upload, mã loại) from a correction: an upload box id or a document type id."""

    if correction in box_ids():
        return correction, ""
    doc_type = get_type(correction)
    if doc_type is None:
        raise ValueError(f"'{correction}' không phải tên ô upload ({', '.join(sorted(box_ids()))}) "
                         f"hay mã loại hồ sơ trong document_matrix.yaml")
    return doc_type.group_id, correction


def classify_file(supervisor: Any, path: str) -> dict[str, Any]:
    """Read one file and classify it against the WHOLE matrix (no upload box). One manifest row."""

    name = Path(path).name
    try:
        content, read_method = extract_document_text_with_method(
            path, ocr_timeout_seconds=float(os.getenv("OCR_TIMEOUT_SECONDS") or "120"))
        note = ""
    except Exception as exc:  # noqa: BLE001 — an unreadable file still gets a row
        content, read_method, note = "", "", f"Không đọc được file: {type(exc).__name__}: {exc}"
    content = truncate_text(content, supervisor.config.max_chars_per_document)
    result = supervisor._classify_document(name, content, "")          # same classifier as the main run
    type_id = result.get("document_type") or ""
    doc_type = get_type(type_id)
    confidence = float(result.get("confidence") or 0.0)
    if result.get("classifier_error"):
        method = "từ khóa (LLM lỗi)"
        note = "; ".join(filter(None, [note, f"LLM lỗi: {result['classifier_error']}"]))
    elif "routing_unambiguous" in result:                                # rule result carries its flags
        method = "từ khóa"
    else:
        method = "LLM"
    if doc_type is None:
        method = "không nhận diện"
    review = doc_type is None or bool(result.get("classifier_error")) or confidence < REVIEW_CONFIDENCE
    return {
        "file_goc": path, "o_upload": doc_type.group_id if doc_type else FALLBACK_BOX,
        "ma_loai": type_id, "loai_ho_so": doc_type.short_label if doc_type else "",
        "nguon": source_for_type(type_id) if doc_type else "", "do_tin_cay": round(confidence, 2),
        "cach_phan_loai": method, "can_xem_lai": "Có" if review else "",
        "ly_do": str(result.get("reasoning") or "")[:300], "doc_bang": read_method, "file_dich": "",
        "ghi_chu": note,
    }


def _previous_copies(manifest: Path) -> list[Path]:
    if not manifest.is_file():
        return []
    with manifest.open(encoding="utf-8-sig", newline="") as handle:
        return [Path(row["file_dich"]) for row in csv.DictReader(handle) if row.get("file_dich")]


def _free_name(folder: Path, name: str) -> Path:
    target, stem, suffix, n = folder / name, Path(name).stem, Path(name).suffix, 2
    while target.exists():
        target, n = folder / f"{stem}_{n}{suffix}", n + 1
    return target


def sort_case(supervisor: Any, case_id: str, raw_dir: Path, cases_dir: Path, manifest_dir: Path,
              corrections: dict[str, str] | None = None) -> dict[str, Any]:
    """Classify every file of RAW_DIR/<case> and copy it into CASES_DIR/<case>/<box>/."""

    source, target = Path(raw_dir) / case_id, Path(cases_dir) / case_id
    if not source.is_dir():
        raise FileNotFoundError(f"Không có thư mục hồ sơ thô {source}")
    if source.resolve() == target.resolve():
        raise ValueError("RAW_DIR và CASES_DIR phải là hai thư mục khác nhau (file gốc không bị chép đè)")
    corrections = corrections or {}
    targets = {name: _target_box(value) for name, value in corrections.items()}   # bad value → stop BEFORE copying
    manifest = Path(manifest_dir) / f"{case_id}.csv"
    for old in _previous_copies(manifest):          # rerun (e.g. after a correction): drop last copies
        if old.is_file() and target.resolve() in old.resolve().parents:
            old.unlink()

    unknown = set(corrections) - {Path(p).name for p in discover_documents([str(source)], MAX_FILES_PER_CASE)}
    rows, seen = [], {}
    for path in discover_documents([str(source)], MAX_FILES_PER_CASE):
        name = Path(path).name
        print(f"  {name}")
        row = classify_file(supervisor, path)
        if name in targets:
            box, type_id = targets[name]
            row.update({"o_upload": box, "cach_phan_loai": "sửa tay", "can_xem_lai": "",
                        "ghi_chu": "; ".join(filter(None, [row["ghi_chu"], f"phân loại máy: {row['o_upload']}"]))})
            if type_id:
                row.update({"ma_loai": type_id, "loai_ho_so": get_type(type_id).short_label,
                            "nguon": source_for_type(type_id)})
        file_hash = compute_file_hash(path)
        if file_hash in seen:                        # the main run skips duplicates too
            row["ghi_chu"] = "; ".join(filter(None, [row["ghi_chu"], f"trùng nội dung với {seen[file_hash]} — không chép"]))
        else:
            seen[file_hash] = name
            folder = target / row["o_upload"]
            folder.mkdir(parents=True, exist_ok=True)
            destination = _free_name(folder, name)
            shutil.copy2(path, destination)
            row["file_dich"] = str(destination)
        rows.append(row)

    manifest.parent.mkdir(parents=True, exist_ok=True)
    with manifest.open("w", encoding="utf-8-sig", newline="") as handle:   # utf-8-sig: Excel shows Vietnamese
        writer = csv.DictWriter(handle, fieldnames=COLUMNS)
        writer.writeheader()
        writer.writerows(rows)

    counts = {box: sum(1 for r in rows if r["o_upload"] == box and r["file_dich"]) for box in sorted(box_ids())}
    return {"case": case_id, "files": len(rows), "can_xem_lai": sum(1 for r in rows if r["can_xem_lai"]),
            **counts, "sua_tay_khong_thay_file": ", ".join(sorted(unknown)), "bang_phan_loai": str(manifest)}


def sort_cases(supervisor: Any, case_ids: list[str], raw_dir: Path, cases_dir: Path, manifest_dir: Path,
               corrections: dict[str, dict[str, str]] | None = None) -> list[dict[str, Any]]:
    """``sort_case`` for each case; one failing case does not stop the others."""

    summary = []
    for number, case_id in enumerate(case_ids, start=1):
        print(f"[{number}/{len(case_ids)}] {case_id}")
        try:
            summary.append(sort_case(supervisor, case_id, raw_dir, cases_dir, manifest_dir,
                                     (corrections or {}).get(case_id)))
        except Exception as exc:  # noqa: BLE001
            print(f"    → LỖI: {type(exc).__name__}: {exc}")
            summary.append({"case": case_id, "files": 0, "loi": f"{type(exc).__name__}: {exc}"})
    return summary
