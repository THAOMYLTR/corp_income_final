# Running on Databricks — step by step

## 1. Get the code (once)

**Workspace → Create → Git folder** → `https://github.com/THAOMYLTR/corp_income_final`, branch
`main`. Later updates: **⋮ → Git → Pull**.

## 2. Tesseract on the cluster (once per cluster)

1. **Compute → your cluster → Edit → Advanced options → Init scripts** → Source *Workspace* →
   path of `scripts/install_tesseract.sh` in the Git folder → **Add** → **Confirm and restart**.
2. Use access mode **Single user**; shared clusters often block init scripts.

Without Tesseract, digital PDFs, Word and Excel still work; scans and photos do not.

## 3. Packages

The notebook does not install packages itself (same as the SME repo). Add a first cell, run it
once per cluster start:

```python
%pip install -r requirements.txt
dbutils.library.restartPython()
```

If the cluster cannot reach PyPI, ask the admin to install `requirements.txt` on the cluster.

## 4. Model — Claude Sonnet 5.5 of the bank (notebook cell 2)

The run uses the bank's endpoint `analytics_ai.rmd_bau.claude-sonnet-5-5-rmd_bau` for all three roles
(`MODEL_DOCUMENT`, `MODEL_ECONOMY`, `MODEL_PREMIUM`). Put the connection in `.env` (template:
`.env.example`):

```env
DATABRICKS_SERVING_BASE=https://<workspace>.cloud.databricks.com/serving-endpoints
DATABRICKS_API_TOKEN=<token>
```

The code calls `{DATABRICKS_SERVING_BASE}/{endpoint name}/invocations`. The URL and token can also be
set in cell 2 (steps 1 and 2 of the "ĐANG DÙNG" block: workspace URL from `spark.conf`, token from
`dbutils.secrets`); cell 2 prints the full URL it will call and whether a token is set. The team's
older name `ANTHROPIC_API_BASE` is still read — same value, a Databricks URL, not the Anthropic API.
Cell 2 sets `LLM_PROVIDER=databricks_invocations`, the model names, `LLM_EFFORT=medium`,
`LLM_MAX_TOKENS=32000`, `LLM_TIMEOUT_SECONDS=300`; values set there win over `.env`.

**Sonnet 5.5 takes no temperature** (HTTP 400) and always thinks before answering. The code sends
no temperature; depth of thinking is the **effort** set per role in cell 4 (Config): `low` for
classification, legal representative, tax / disputes; `medium` for legal basics, shareholders,
BCTC and the report writer. If the endpoint refuses `output_config`, set
`LLM_EFFORT_PARAM=reasoning_effort` in cell 2.

Cell 5 (`check_llm_setup(config)`) makes one tiny call per model and stops with the cause and the
fix if one fails — run it after any change. Other providers (OpenAI, Databricks serving, Anthropic
API) are the "THAY THẾ" blocks of cell 2.

## 5. The dossier

Upload to a Volume, one folder per upload box — the same boxes as the SME repo:

```
/Volumes/<catalog>/<schema>/<volume>/khdn_abc/
├── ho_so_phap_ly/            GCN_DKDN.pdf, dieu_le.pdf, so_dang_ky_thanh_vien.pdf,
│                             QD_bo_nhiem.pdf, QD_xu_phat.pdf, ban_an.pdf
├── ho_so_tai_chinh/          thong_bao_no_thue.pdf, C12_BHXH.pdf, thuyet_minh_BCTC.pdf
├── ho_so_noi_bo/             masothue_<MST>.pdf, cong_dkdn.png, BCDE_export.xlsx
├── ho_so_soan_thao_noi_bo/   BCTD_<KH>.pdf (báo cáo khảo sát thực địa)
├── ho_so_vay_von/, ho_so_tai_san_dam_bao/   recognised, not used by items 1-4
└── ho_so_khac/               anything else
```

A file outside every box is skipped and named in the step log. Files not sorted yet → run
`sort_documents.ipynb` first: it classifies them and copies each into its box. In cell 3 of the
main notebook set `CASES_DIR = Path("/Volumes/.../ho_so")`, `TESTCASE_IDS = ["khdn_abc", ...]`
(folder names inside it), `LOAN_DATE`, `BORROWER_NAMES`, and `OUTPUT_DIR = Path("/Volumes/.../logs")`.
Set `OCR_CACHE_DIR` to a Volume folder (cell 2) so a file is OCR'd only once across runs.

## 6. Run All

Cells 1 → 8 set up and check the model; cell 10 (**Run**) runs every case of `TESTCASE_IDS` one
after another and shows one row per case: `OK` / `THIẾU TRÍCH XUẤT` (an extraction pass failed —
listed) / `LỖI`. Each case is saved to `OUTPUT_DIR/<case>_<time>/` (report
`final_response_<case>.pdf / .md`, `corp_income.json / .xlsx`, `ocr/`); the summary to
`OUTPUT_DIR/batch_<time>.json`. Cell 12 shows one case's report. Then check the reports with
`eval_post_run.ipynb` (same `OUTPUT_DIR`, `TESTCASE_IDS`).

## 7. Troubleshooting

| Message | Fix |
|---|---|
| Anything about the model | Run the **`check_llm_setup(config)`** cell: it shows which settings are set (keys masked), whether `.env` exists, and the **root cause** of a failed call with the fix |
| `MODEL_… is not set` but it is in `.env.example` | `.env.example` is never read — the file must be named `.env`, or set `os.environ[...]` in cell 2 (after any `restartPython()`) |
| `400` mentioning `temperature` / `top_p` | Sonnet 5.5 refuses sampling parameters: a `build_llm(..., temperature=…)` call or old code is still sending one — remove it, use `effort` |
| `400` mentioning `output_config` / `effort` | Set `LLM_EFFORT_PARAM=reasoning_effort` in cell 2; or `LLM_EFFORT=` (empty) to send none |
| An extraction fails with cut / invalid JSON, or times out | Thinking uses output tokens and time: `LLM_MAX_TOKENS=32000`, `LLM_TIMEOUT_SECONDS=300` (cell 2) |
| MLflow `PydanticSerializationUnexpectedValue … 'reasoning'` | Only a logging warning (the answer carries a thinking block); results are fine. Hide: `logging.getLogger("mlflow").setLevel(logging.ERROR)` |
| `Connection error.` | Only a wrapper; the check cell prints the cause behind it (DNS, firewall, certificate, proxy) |
| `MODEL_… is not set` / `LLM_PROVIDER=… needs …` | Cell 2 (or `.env`) — the named variable |
| `401` / `authentication` | Wrong or expired key |
| `404` / `not_found` | Wrong model or endpoint name, or base URL |
| `No module named 'cv2'` (or another package) | Run the step 3 cell: `%pip install -r requirements.txt` **then** `dbutils.library.restartPython()`, and re-run from the top. OpenCV is `opencv-python-headless` |
| `TesseractNotFoundError` | Init script not applied (step 2) |
| Vietnamese OCR is gibberish | `tesseract-ocr-vie` missing (step 2) |
| `skipped N file(s) under no upload box` | Put the files inside the box folders (step 5) |
| A document's type is wrong or empty | Better filename, or the right box; `ocr/<file>.txt` shows what was read |
| A field is wrong | `ocr/<file>.txt`: wrong there = scan quality; right there = tighten `config/prompts/<item>_extraction.md` |
| `Skipped PDF export` | WeasyPrint libraries missing; `.md` and `.xlsx` are saved anyway |
