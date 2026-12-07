# Corp Income — Thẩm định nguồn thu doanh nghiệp

A **LangGraph** pipeline that reads a corporate (KHDN) dossier and writes the
**"Phụ lục 01 — Thẩm định nguồn thu doanh nghiệp"** report for a retail borrower whose repayment
source is a company they own or hold capital in. This repo runs the **Corp Income Agent (CIA)** of
the BRD document matrix.

- **Business rules** — one consolidated Instruction, latest logic only:
  [src/templates/corp-income-guidance.md](src/templates/corp-income-guidance.md)
- **Report layout** — [src/templates/corp-income-structure.md](src/templates/corp-income-structure.md)
- **Where every cell of the report comes from** (source documents, code or LLM, rule, file to check):
  [docs/TRUY-NGUON-OUTPUT.md](docs/TRUY-NGUON-OUTPUT.md)
- **LLM** — Claude Sonnet 5.5 through the bank's Databricks endpoint; depth set by **effort**, no
  temperature ([Configuration](#configuration)).
- **What changed and when** — [Change log](#change-log)

---

## Table of Contents

- [Workflow](#workflow)
- [The four notebooks](#the-four-notebooks)
- [Inside the pipeline](#inside-the-pipeline)
- [Folders and document matrix](#folders-and-document-matrix)
- [The report](#the-report)
- [Who computes what](#who-computes-what)
- [Project structure](#project-structure)
- [Installation](#installation)
- [Configuration](#configuration)
- [Running it](#running-it)
- [Outputs](#outputs)
- [Tests](#tests)
- [Change log](#change-log)
- [Known limits and open points](#known-limits-and-open-points)

---

## Workflow

```mermaid
flowchart LR
    RAW[("Raw dossiers<br/>RAW_DIR/&lt;case&gt;/…")] --> S["① sort_documents.ipynb<br/>classify every file by the<br/>document matrix, copy it<br/>into its upload folder"]
    S --> REV{{"Review table<br/>logs/phan_loai/&lt;case&gt;.csv<br/>fix with CORRECTIONS"}}
    REV --> CASES[("Sorted dossiers<br/>CASES_DIR/&lt;case&gt;/&lt;folder&gt;/")]
    CASES --> M["② local_underwriting_agents.ipynb<br/>run_cases: every case<br/>one after another"]
    M --> OUT[("logs/&lt;case&gt;_&lt;time&gt;/<br/>final_response_&lt;case&gt;.pdf/.md<br/>corp_income.json/.xlsx · ocr/")]
    OUT --> E["③ eval_post_run.ipynb (no LLM)<br/>report vs OCR · tables vs data<br/>Instruction formulas recomputed<br/>coverage score (target 95%)"]
    REV -. "reviewed labels" .-> C["④ compare_classifiers.ipynb<br/>accuracy + cost of the<br/>classification model<br/>(e.g. Sonnet vs GLM)"]
```

Already-sorted dossiers skip ①. ④ is optional: it picks the model used for classification.

---

## The four notebooks

| # | Notebook | Calls the LLM | What it does | Main output |
|---|---|---|---|---|
| ① | [sort_documents.ipynb](sort_documents.ipynb) | only on ties | Reads each raw file (OCR if scanned), classifies it with the **same** classifier as the pipeline, **copies** it into `CASES_DIR/<case>/<upload folder>/` (originals untouched). Unrecognised → `ho_so_khac`. | `logs/phan_loai/<case>.csv` — type, folder, confidence, method, "cần xem lại" |
| ② | [local_underwriting_agents.ipynb](local_underwriting_agents.ipynb) | yes | Runs every case of `TESTCASE_IDS` one after another; one failing case does not stop the batch. | `logs/<case>_<time>/…`, summary `logs/batch_<time>.json` |
| ③ | [eval_post_run.ipynb](eval_post_run.ipynb) | no | Checks each final report: A. names / numbers vs OCR text · B. tables vs `corp_income.json` · C. Instruction formulas and groups recomputed by independent code · D. LLM cells. Scores **coverage** = template items shown and correct / items present in the dossier. | `eval_<time>.csv`, `coverage_<time>.csv`, per case `eval_…csv`, `coverage_…csv` |
| ④ | [compare_classifiers.ipynb](compare_classifiers.ipynb) | yes | Runs two or more models on reviewed labels with the pipeline's own prompt: accuracy (all files / ambiguous files / pipeline), stability across runs, tokens, cost per 1,000 files. | `logs/so_sanh_phan_loai_<time>.csv` |

Use the same `CASES_DIR`, `OUTPUT_DIR` and `TESTCASE_IDS` in ①, ② and ③.

---

## Inside the pipeline

Deterministic LangGraph — no LLM decides the next step.

```mermaid
flowchart TD
    START(["run_cases → supervisor.process(case folder, loan date, borrower)"]) --> D["discover_documents<br/>files inside the 7 upload folders"]
    D --> C["classify_documents<br/>read: PDF text layer / OCR / Word / Excel<br/>keywords vs document_matrix.yaml<br/>LLM only when two types are close"]
    C --> G{"evidence_gap_check<br/>any legal document?"}
    G -->|no| STOP(["END — says what is missing"])
    G -->|yes| X["extract_documents — LLM copies values into JSON<br/>M1 legal basics · M2 shareholders · M3 legal rep · M4 tax / disputes<br/>M5 BCTC · M6 VAT · M7 CIC S10A/R20 · M8 business plan · M9 business model"]
    X --> R["fetch_reference_data<br/>internal / external data, watchlist"]
    R --> CODE["CIA — code<br/>checks, ratios, warnings, groups (finance · bureau · corp),<br/>business-model diagram, tables, income value"]
    CODE --> CA["LLM — credit assessment<br/>decision forced by the corp group:<br/>Bad → Không sử dụng · Normal → tối đa có điều kiện"]
    CA --> W["LLM — writes the 6 free-text cells<br/>framed by corp-income-cell-specs.md"]
    W --> OUT(["final_response .md/.pdf · corp_income .json/.xlsx<br/>*_extraction.json · ocr/"])
```

Every LLM call goes through one pacer (`src/utils/rate_limit.py`): requests per minute and
429 retries (`LLM_REQUESTS_PER_MINUTE`, `LLM_RATE_LIMIT_RETRIES`).

---

## Folders and document matrix

The matrix is [src/agents/documents/document_matrix.yaml](src/agents/documents/document_matrix.yaml) —
the single source of truth: each document type's matrix code, matrix agents, validation checklist,
keywords, and which extraction passes run on it.

| Folder | Matrix | What goes in |
|---|---|---|
| `ho_so_phap_ly` | I | ĐKKD / GCN ĐKDN, điều lệ, sổ cổ đông / thành viên, chuyển nhượng vốn · giấy phép ngành nghề · quyền sử dụng nhà xưởng · báo cáo khảo sát thực địa · QĐ bổ nhiệm, xử phạt, tranh chấp |
| `ho_so_tai_chinh` | II | BCTC 2 năm, thuyết minh · tờ khai VAT (or sao kê, phần mềm bán hàng) · chi tiết tồn kho / TK 131 / TK 331 · nợ thuế, BHXH |
| `ho_so_vay_von` | III | phương án kinh doanh / đề nghị cấp tín dụng · hợp đồng, hóa đơn đầu vào – đầu ra |
| `ho_so_tai_san_dam_bao` | IV | TSBĐ, chứng thư định giá (not read by CIA) |
| `ho_so_noi_bo` | V | CIC doanh nghiệp (S10A, R20) · blacklist · tra cứu bên ngoài (masothue, bocaodientu…) · dữ liệu nội bộ (T24, BCDE, BEP, DBX) |
| `ho_so_soan_thao_noi_bo` | VII | báo cáo khảo sát và đề xuất tín dụng, ảnh khảo sát |
| `ho_so_khac` | VIII | anything else (read as context) |

Filing guide for the people preparing dossiers (Vietnamese): [docs/HUONG-DAN-XEP-HO-SO.md](docs/HUONG-DAN-XEP-HO-SO.md).
Not sorted yet → notebook ①.

---

## The report

| Section | Content |
|---|---|
| **1. Pháp lý** | a. ID T24 · MST · năm thành lập (ngày đăng ký lần đầu) · NĐDPL · tình trạng hoạt động (đỏ đậm khi không hoạt động) · b. thành viên góp vốn / ban lãnh đạo: tỷ lệ, chức vụ, quan hệ, ảnh hưởng, năng lực; người vay "(*)" · Cảnh báo pháp lý |
| **2. Hoạt động kinh doanh** | Sản phẩm / dịch vụ · Địa chỉ (TSC, nhà xưởng, kho hàng) · sơ đồ mô hình HĐKD · Cảnh báo HĐKD |
| **3. Tài chính** | Nguồn · a. cơ cấu tài sản: khoản mục ≥ 20% tổng TS, N-2 / % / N-1 / %, HSTT · b. DTT, LNST, tăng / giảm, ROS — each with the code's comments |
| **4. Dư nợ tại TCTD** | Table per TCTD + chart of the debt by month (CIC S10A) · nợ cần chú ý, nợ xấu |
| **5. Kết luận nguồn thu** | a. dự phóng theo PAKD (only with a PAKD) · b. Đề xuất + giá trị nguồn thu |

Change the layout in `corp-income-structure.md` — no Python change, as long as the
`{{placeholders}}` stay.

---

## Who computes what

**Code** does every number, check, warning, group and the income value; the **LLM** copies values
out of documents (extraction), gives one credit assessment, and writes 6 cells. The full rules are in
the [Instruction](src/templates/corp-income-guidance.md); every cell is traced in
[docs/TRUY-NGUON-OUTPUT.md](docs/TRUY-NGUON-OUTPUT.md).

| Area | Rule (current) | Done by | Where |
|---|---|---|---|
| Legal | Field priority ĐKKD → Điều lệ → Sổ cổ đông → thực địa; founding date = earliest first registration (full date wins; year only → 01/01/year); TNHH MTV / DNTN owner 100%; mismatches warned in 1b | code | `calculator/legal_checks.py`, `utils/report/appendix_context.py` |
| Business model | Source priority, top 5 by value, suppliers left / buyers right, nothing invented | code (M9 only reads each document) | `calculator/business_model.py` |
| Industry | Name picked from the TCB table (M9); ROS / growth looked up for the company's segment | LLM + code | `calculator/industry.py`, `templates/bang-nganh-tcb.csv` |
| Finance | Audited BCTC before tax BCTC; TT133 derivation; HSTT, ROS, growth; earnings quality = (LN khác + DT TC) / LNTT; BCTC anomalies; Bad / Good / Normal finance (Good: growth > 0%, ROS > 0, HSTT ≥ 1) | code | `calculator/financial_metrics.py` |
| CIC | Report ≤ 31 days; table per TCTD (bank short names); nợ cần chú ý / nợ xấu; Bad / Good / Normal bureau | code | `calculator/cic_metrics.py`, `calculator/banks.py` |
| Corp group | Bad: not operating · **MST** not consistent · < 12 months · Bad finance · Bad bureau. Good: Good finance + Good bureau + not Bad | code | `appendix_context.corp_group` |
| Income value | LNST hợp lý (historical, or PAKD: DT = min[PAKD; max(VAT; DT × (1 + g × 1,5 if Good))], ROS = min{PAKD; max[N; ngành]}) − (gốc TDH − khấu hao; 0 if unknown) × tỷ lệ góp vốn of the borrower | code | `financial_metrics.income_estimate` |
| Decision | Use / use with conditions / do not use — forced by the corp group | LLM, guarded by code | `agents/report_writer.py`, `config/prompts/credit_assessment.md` |
| Free text | Sản phẩm / dịch vụ, 3 addresses, Cảnh báo HĐKD, Đề xuất | LLM, one frame per cell | `templates/corp-income-cell-specs.md`, `config/prompts/report_writer.md` |

---

## Project structure

```
.
├── sort_documents.ipynb              # ① classify raw files into the upload folders
├── local_underwriting_agents.ipynb   # ② run the cases → reports
├── eval_post_run.ipynb               # ③ check the reports (no LLM), coverage score
├── compare_classifiers.ipynb         # ④ accuracy + cost of classification models
├── config/prompts/                   # every LLM prompt, one Markdown file each
├── src/
│   ├── config.py                     # build_llm (provider, effort, max tokens) and Config
│   ├── llm_check.py                  # check_llm_setup: one test call per model
│   ├── prompts.py                    # the only reader of config/prompts/
│   ├── agents/
│   │   ├── supervisor.py             # LangGraph + extraction passes M1–M9
│   │   ├── specialist.py             # CIA: records → checks → template → LLM cells
│   │   ├── report_writer.py          # credit assessment + free-text cells
│   │   ├── documents/                # discovery, classification, document_matrix.yaml
│   │   ├── extraction/               # one module per pass (LLM → JSON)
│   │   └── calculator/               # legal_checks, financial_metrics, cic_metrics, banks,
│   │                                 # business_model, industry, borrowers
│   ├── eval/
│   │   ├── post_run.py               # ③ checks A–D
│   │   ├── coverage.py               # ③ coverage score
│   │   └── classifier_compare.py     # ④ model comparison
│   ├── templates/
│   │   ├── corp-income-guidance.md   # the Instruction (business rules, consolidated)
│   │   ├── corp-income-structure.md  # the report layout
│   │   ├── corp-income-cell-specs.md # frame of each LLM-written cell
│   │   ├── bang-nganh-tcb.csv        # TCB industry table: segment × industry (ROS, growth)
│   │   ├── bang-phan-bo-nganh.csv    # industry allocation table
│   │   ├── bang-viet-tat-ngan-hang.txt  # bank short names (4a)
│   │   └── danh-sach-kiem-toan-loai-tru.txt  # excluded auditors (Bad finance)
│   └── utils/
│       ├── batch.py                  # run_cases, save_run
│       ├── sorting.py                # ① sort_cases
│       ├── rate_limit.py             # requests-per-minute pacer, 429 retries
│       ├── reading/                  # OCR, PDF, Word, Excel (+ OCR cache)
│       └── report/                   # report HTML / PDF, chart, diagram, Excel export
├── samples/<case>/<folder>/          # dossiers (git-ignored)
├── logs/                             # outputs (git-ignored)
├── testing/                          # unittest, no API key needed
├── scripts/install_tesseract.sh      # Databricks cluster init script
└── docs/                             # change log, cell tracing, filing guide, Databricks set-up
```

---

## Installation

Python 3.11+ and **Tesseract OCR** with Vietnamese:

```bash
brew install tesseract tesseract-lang                     # macOS
sudo apt-get install tesseract-ocr tesseract-ocr-vie      # Ubuntu / Databricks (scripts/install_tesseract.sh)
pip install -r requirements.txt
```

PDF export needs WeasyPrint's native libraries; without them the `.md`, `.xlsx` and JSON files are
still saved. Databricks: [docs/DATABRICKS.md](docs/DATABRICKS.md).

---

## Configuration

`.env` (template: [.env.example](.env.example)); on Databricks, values set in **cell 2** of the
notebooks win over `.env`.

```env
# Bank endpoint (Databricks): the code calls {DATABRICKS_SERVING_BASE}/{model}/invocations
LLM_PROVIDER=databricks_invocations
DATABRICKS_SERVING_BASE=https://<workspace>/serving-endpoints
DATABRICKS_API_TOKEN=…
# Endpoint name — same for the three roles (classification tie-break; legal rep, tax;
# legal, shareholders, BCTC, CIC, writer)
MODEL_DOCUMENT=analytics_ai.rmd_bau.claude-sonnet-5-5-rmd_bau
MODEL_ECONOMY=analytics_ai.rmd_bau.claude-sonnet-5-5-rmd_bau
MODEL_PREMIUM=analytics_ai.rmd_bau.claude-sonnet-5-5-rmd_bau
# low | medium | high — default; the notebook sets it per role
LLM_EFFORT=medium
# or reasoning_effort if the endpoint refuses output_config
LLM_EFFORT_PARAM=output_config
# thinking counts toward the output tokens
LLM_MAX_TOKENS=32000
LLM_TIMEOUT_SECONDS=300
# 0 = learn the limit from 429s
LLM_REQUESTS_PER_MINUTE=0
# ① and ② then OCR each file only once
OCR_CACHE_DIR=/Volumes/…/ocr_cache
```

`DATABRICKS_SERVING_BASE` is the Databricks URL of the serving endpoints. The team's older name for the
same value, `ANTHROPIC_API_BASE`, is still read — it never meant the Anthropic API. In `.env` a comment
must sit on its own line: `KEY=   # comment` turns the comment into the value.

**Sonnet 5.5 and effort.** Claude Sonnet 5.5 rejects `temperature` / `top_p` / `top_k` (HTTP 400)
and always thinks first. `build_llm` therefore sends **no temperature** unless a call passes one, and
sets the depth of thinking with **effort**:

| Role (notebook ② cell Config) | Effort |
|---|---|
| classification · legal rep · tax / disputes | `low` |
| legal basics · shareholders · BCTC · writer + credit assessment | `medium` |

Effort changes how much the model thinks, not randomness: runs can differ slightly — numbers,
groups and the income value are code and do not. Measure stability with ③ (run a case twice).
Another provider: `LLM_PROVIDER=openai | anthropic | databricks`; an older model that still takes a
temperature: `build_llm(..., temperature=0.0, effort="")`. After any change run the
`check_llm_setup(config)` cell — one test call per model.

---

## Running it

1. **Sort** (raw dossiers only) — ① `sort_documents.ipynb`: `RAW_DIR`, `CASES_DIR`, `TESTCASE_IDS`
   → run → check the rows "cần xem lại" → fix with `CORRECTIONS` and run again.
2. **Run** — ② `local_underwriting_agents.ipynb`, cell 3:
   ```python
   CASES_DIR = PROJECT_ROOT / "samples"  # or Path("/Volumes/.../ho_so")
   TESTCASE_IDS = ["case_1", "case_2"]  # case folder names
   PER_CASE = {}                        # per-case overrides, e.g. {"case_2": {"borrower_names": [...]}}
   LOAN_DATE = None                     # 12-month / 31-day checks end here; None = today
   BORROWER_NAMES = []                  # [] = found in the dossier
   ANNUAL_LT_PRINCIPAL = None           # nghĩa vụ trả gốc TDH hằng năm (đồng), if known
   ```
   Cells in order: imports → LLM settings → parameters → Config → `check_llm_setup` → imports → **Run**.
   The summary shows each case as `OK` / `THIẾU TRÍCH XUẤT` / `LỖI`; the last cell shows one report.
3. **Check** — ③ `eval_post_run.ipynb` with the same `OUTPUT_DIR` and `TESTCASE_IDS`: summary per case
   (ĐẠT / LỆCH / CẢNH BÁO, coverage), then every row to look at.
4. **Choose the classification model** (optional) — ④ `compare_classifiers.ipynb`.

---

## Outputs

`logs/<case>_<yyyymmdd_hhmmss>/`:

| File | Content |
|---|---|
| `final_response_<case>.pdf` / `.md` | The report |
| `corp_income.json` | Checks with evidence, financials (`_source` = file of each number, `_derived` = computed by TT133), CIC, groups, income estimate, credit assessment, business model |
| `corp_income.xlsx` | The same as tables, with a **"Nguồn"** column per value; sheet "Hồ sơ" = matrix checklist per file |
| `<pass>_extraction.json` | What the LLM copied out of each document (`printed_unit` = unit printed on the BCTC) |
| `ocr/<file>.txt` | The text read from each file — check here first when a value is wrong |
| `eval_final_response_<case>.csv`, `coverage_final_response_<case>.csv` | Written by ③ |

Also in `logs/`: `batch_<time>.json` (②), `phan_loai/<case>.csv` (①), `eval_<time>.csv` /
`coverage_<time>.csv` (③), `so_sanh_phan_loai_<time>.csv` (④).

---

## Tests

```bash
python -m unittest testing.test_rate_limit testing.test_display_2910 testing.test_display_1311 \
    testing.test_site_visit_2910 testing.test_prompts testing.test_config testing.test_document_classification \
    testing.test_reading testing.test_corp_income_workflow testing.test_brd_1610 testing.test_brd_2710 \
    testing.test_sorting_3011 testing.test_eval_post_run_0112 testing.test_classifier_compare_0412
```

No API key needed: `test_corp_income_workflow` runs the whole graph with fake LLM answers.

---

## Change log

Newest first; each file lists what changed and which files to copy.

| Date | File | Summary |
|---|---|---|
| 04/12 | [CHANGES-0412](docs/CHANGES-0412.md) | Sonnet 5.5: effort instead of temperature · Instruction consolidated · notebook ④ |
| 02/12 | [CHANGES-0212](docs/CHANGES-0212.md) | Founding date: full date wins, year only → 01/01/year |
| 01/12 | [CHANGES-0112](docs/CHANGES-0112.md) | Notebook ③ post-run eval + coverage score |
| 30/11 | [CHANGES-3011](docs/CHANGES-3011.md) | Notebook ① document sorting |
| 17/11 | [CHANGES-1711](docs/CHANGES-1711.md) | Bad / Good corp criteria (only MST mismatch → Bad) |
| 13/11 | [CHANGES-1311](docs/CHANGES-1311.md) | 1b / 4a fixes, 3a two % columns, bank names |
| 12/11 | [CHANGES-1211](docs/CHANGES-1211.md) | Instruction final, many cases per run |
| 10/11 | [CHANGES-1011](docs/CHANGES-1011.md) | Excluded auditor, long-term debt rule, earnings quality, 429 pacing |
| 05/11 | [CHANGES-0511](docs/CHANGES-0511.md) | Output template 05/11, TCB industry tables |
| 29/10 · 27/10 · 16/10 | [BRD-2910](docs/CHANGES-BRD-2910.md) · [BRD-2710](docs/CHANGES-BRD-2710.md) · [BRD-1610](docs/CHANGES-BRD-1610.md) | BRD rounds and document matrix |

---

## Known limits and open points

- **TT133 derivation scope** — TSNH / Nợ NH are derived whenever the TSNH line is not read, also on a
  TT200 BCTC where the LLM missed line 100; the report does not flag derived values yet (only
  `_derived` in the JSON, and a CẢNH BÁO in ③). Open: restrict to TT133 and flag on the report.
- **No temperature on Sonnet 5.5** — LLM steps can vary slightly between runs; measure with ③.
- **Eval (③)** — does not yet recompute the PAKD projection (5a) nor the ≥ 20% row selection of 3a;
  bureau checked on bad / special-mention debt only. OCR misreads show as LỆCH — compare with `ocr/`.
- **Photos** — only the text OCR reads from a photo is used, not the picture itself.
- **No web lookup** (masothue, bocaodientu): save the lookup page into `ho_so_noi_bo`, or pass it as
  `EXTERNAL_DATA`.
- **Matrix validation** (đủ dấu, đủ trang, chữ ký…) is a checklist in the Excel "Hồ sơ" sheet; only
  the date rule (CIC ≤ 31 days) is checked in code.
- Customer files and outputs are git-ignored — keep them in a Volume.
