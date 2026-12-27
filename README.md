# LinkPatram

**Reference-aware multilingual document intelligence for Bharat**  
*BharatGen Patram Innovision — Track 2 (Read, then retrieve)*

> **Connect the pages. Recover the context. Verify the answer.**

## Submission materials

- [Two-page technical report](LinkPatram_2Page_Report.pdf)
- [Narrated animated walkthrough (YouTube, 1080p)](https://youtu.be/Ns7fOR4rD6A) · 2 minutes 57 seconds · neural male voiceover ([local copy](docs/demo-walkthrough.mp4))
- [Live Evidence Studio (Render)](https://linkpatram.onrender.com) · full 4-view sidebar UI + CPU PDF upload *(may take ~30–50s to wake on free tier)*
- [Instant recorded walkthrough (GitHub Pages)](https://anand060218.github.io/LinkPatram/) · embedded PDF page images (no cold start)
- [Audit V4 predictions](audit_v4.py) with `python audit_v4.py`

The public walkthrough uses recorded predictions. The live Evidence Studio on
[Render](https://linkpatram.onrender.com) (or locally via `python ui_app.py`)
can inspect uploaded PDFs using CPU text extraction. Patram inference runs in the
Kaggle notebook. The [GitHub Pages walkthrough](https://anand060218.github.io/LinkPatram/)
serves recorded cases with embedded source-page images immediately in the browser.

## Language coverage

The adaptive retriever now detects Devanagari, Bengali, Gurmukhi, Gujarati,
Odia, Tamil, Telugu, Kannada, Malayalam, Sinhala and Arabic-script questions
and gives semantic retrieval more weight. This is code-level routing support,
not a measured accuracy claim. The saved GPU evaluation measures English and
Tamil questions only. Other languages require labelled tests and GPU runs
before a performance claim can be made.

## Verified addition prototype

The current pipeline includes an optional addition step for two-document sum
questions. Patram reads two operands, the code checks each number against its
cited page transcription, verifies matching units, and performs the sum with
`Decimal`. Invalid operands return an error rather than an unsupported sum.
This code passed local unit tests. It has **not** been rerun on GPU, so the
published V4 result remains 11/12 exact answers. See `verified_math.py` and
`test_verified_math.py`.

## Start here — current release

### One-command evaluation

After installing `requirements-ui.txt`, run `python run_evaluation.py` to run
unit tests and independently recompute the archived V3 and V4 metrics. Results
are written to `runs_evaluation/summary.json`. This mode uses saved predictions.
For fresh inference, use `python run_evaluation.py --full-gpu` on a configured
GPU host. It runs V3 dataset pipelines with all three readers, then V4. Install
`requirements.txt`, Tesseract OCR, obtain model access and configure the dataset
PDFs first. See [REPRODUCE.md](REPRODUCE.md) for setup and limitations.

```bash
pip install -r requirements-ui.txt
python -m pytest -q
python audit_results.py
python ui_app.py
```

Open http://127.0.0.1:8000. The redesigned document studio includes searchable
English/Tamil recorded cases, side-by-side source pages with enlargement, method
comparison, JSON exports, an evaluation notebook, and live CPU PDF inspection.
Recorded Patram answers and live CPU analysis are clearly separated.

The 2026-12-26 audit recomputed headline metrics and checked raw citation mappings
for all 474 V3 predictions: **no mismatches**. This verifies stored artifacts,
not a fresh GPU reproduction. New answer runs use validated image-index citations.

**New unseen test (GPU COMPLETE):** [Kaggle_V4_Unseen.ipynb](Kaggle_V4_Unseen.ipynb) ran on Kaggle GPU T4 × 2 (`1,107.51s`, commit `a8e2f5f`) over 14 frozen English questions and 20 pages from two unseen ISRO brochures (`aditya_l1.pdf`, `chandrayaan3.pdf`). On 120-dpi rasterized copies (no text layer), `raster_pymupdf` collapsed to **41.7% Hit@2 / 25.0% AllEv@2**, while **Patram 1.5–7B** (`hybrid_flat`, `hybrid_structural`, `compressed512`) achieved **100.0% Hit@2 & AllEv@2**, **91.7% Exact Match (11/12)**, **Abstention F1 = 1.000**, and **0 citation errors** across all 84 rows. Results are saved in [`results/v4_unseen_gpu/`](results/v4_unseen_gpu/). Rasterized copies are synthetic stress tests, not archival scans. See [benchmark protocol](benchmarks/unseen_v4/README.md).

**Two-page technical report (PDF):** [LinkPatram_2Page_Report.pdf](LinkPatram_2Page_Report.pdf) (generator: [report/build_report.py](report/build_report.py)).

### Corpus & Evaluation Coverage (13 Full PDFs · 185 Pages · 93 Questions)

| Benchmark | PDFs Included (page counts) | PDFs | Pages | Questions | Status |
|---|---|---:|---:|---:|---|
| **BharatCrossRef-v2** | `budget_speech_2025_26.pdf` (60), `receipt_budget_annex7_2026.pdf` (24), `rbi_msme_master_direction_2026.pdf` (15), `pmkisan_guidelines.pdf` (12), `key_to_budget_2026.pdf` (10), `budget_stat4a.pdf` (7), `budget_stat7.pdf` (2), `budget_stat2a.pdf` (1), `budget_stat2b.pdf` (1) | 9 | 132 | 60 (30 EN+TA pairs) | **V3 GPU Complete** (0 errors) |
| **MMLongBench-Doc** | `05-03-18-political-release.pdf` (17), `0b85477387a9d0cc33fca0f4becaa0e5.pdf` (16) | 2 | 33 | 19 (11 answerable) | **V3 GPU Complete** (0 errors) |
| **Unseen V4 (ISRO)** | `aditya_l1.pdf` (8), `chandrayaan3.pdf` (12) | 2 | 20 | 14 (12 answerable) | **V4 GPU Complete** (0 errors) |
| **Total** | — | **13** | **185** | **93** | **All Runs Complete** |

### 6. Unseen V4 GPU Results (ISRO Brochures, 20 pages, 14 queries, 12 answerable; 1,107.5s on T4 × 2)

| Condition | `flat` (BM25) Hit@2 / AllEv@2 | `hybrid_structural` Hit@2 / AllEv@2 | `compressed512` Hit@2 / AllEv@2 | Patram Visual QA (EM / Abs F1 / Err) |
|---|---|---|---|---|
| **Digital PyMuPDF** | 100.0% / 91.7% | **100.0% / 100.0%** | **100.0% / 100.0%** | — |
| **Raster PyMuPDF** *(no text layer)* | 41.7% / 25.0% | 41.7% / 25.0% | 41.7% / 25.0% | — |
| **Raster Tesseract** | 100.0% / 100.0% | 100.0% / 100.0% | 100.0% / 100.0% | — |
| **Raster Patram 1.5–7B** | 100.0% / 91.7% | **100.0% / 100.0%** | **100.0% / 100.0%** | **91.7% (11/12) / 1.000 / 0** |

*Only miss on `hybrid_flat`/`hybrid_structural`/`compressed512`: `ISRO-12` (cross-document mass addition: `4835.7 kg` predicted vs `5375.7 kg` gold). `adaptive` scored 10/12 (83.3% EM, 0.800 Abs F1, 0 errors).*

A document's question context may live on page 7 or 12, while the required answer is buried in an annexure 22–26 pages later (page 33 or 34). LinkPatram parses pages with **Patram 1.5–7B**, embeds them with **Param2-Embedding-1.4B**, builds an explicit **same-document cross-reference graph**, and feeds the structurally paired page images back into Patram for grounded, citation-verified visual answering in **English and Tamil**.

---

## Verified Headline Results (Version 3 Run — GPU T4 × 2)

Evaluated on **BharatCrossRef-v2** (60 queries: 30 paired English–Tamil families, 52 answerable, 8 unanswerable; 132 pages across 9 official Indian government PDFs) and **MMLongBench-Doc** (2 full documents, 33 pages, 19 queries, 11 answerable), at a **fixed 2-page evidence budget** for every system.

### 1. BharatCrossRef-v2 Overall (n = 60 queries, 52 answerable)

| System | Hit@2 | AllEvidence@2 | Exact Match | Strict Num | Abstention F1 | Citation/JSON Errors |
|---|---|---|---|---|---|---|
| `flat` (BM25) | 36/52 (69.2%) | 19/52 (36.5%) | 17/52 (32.7%) | 17/52 (32.7%) | 0.412 | **0** |
| `structural` (BM25 + Graph) | 36/52 (69.2%) | 20/52 (38.5%) | 18/52 (34.6%) | 18/52 (34.6%) | 0.424 | **0** |
| `hybrid_flat` (Param2 2048d) | 49/52 (94.2%) | 30/52 (57.7%) | 31/52 (59.6%) | 31/52 (59.6%) | 0.545 | **0** |
| `hybrid_structural` (2048d + Graph) | 49/52 (94.2%) | 33/52 (63.5%) | **33/52 (63.5%)** | **33/52 (63.5%)** | 0.571 | **0** |
| `compressed512` (512d + Graph) | 49/52 (94.2%) | 33/52 (63.5%) | 32/52 (61.5%) | 32/52 (61.5%) | 0.545 | **0** |
| `adaptive` (Script-Weighted + Graph) | 49/52 (94.2%) | **36/52 (69.2%)** | 32/52 (61.5%) | 32/52 (61.5%) | **0.600** | **0** |

*Switching from free-form `[filename, physical page]` citations (V2: 12–20 errors/system) to deterministic 1-based `evidence_images` indices (V3) eliminated **100% of citation/JSON errors** (0 errors across all systems on both benchmarks) and more than doubled `hybrid_structural` Exact Match from 30.8% → 63.5%.*

### 2. Cross-Reference Category (16 queries = 8 EN + 8 TA families)

| System | AllEvidence@2 | Strict Numeric Match |
|---|---|---|
| `flat` (BM25) | 6/16 (37.5%) | 7/16 (43.8%) |
| `hybrid_flat` (Param2 2048d) | 8/16 (50.0%) | 11/16 (68.8%) |
| `hybrid_structural` (2048d + Graph) | **11/16 (68.8%)** (+18.8 pp) | **13/16 (81.2%)** (+12.5 pp) |
| `adaptive` (Script-Weighted + Graph) | **14/16 (87.5%)** (+37.5 pp) | **14/16 (87.5%)** (+18.8 pp) |

### 3. Tamil Cross-Lingual Retrieval over English PDFs (26 EN / 26 TA answerable)

| System | EN Hit@2 / AllEv@2 | TA Hit@2 / AllEv@2 | TA Strict Num |
|---|---|---|---|
| `flat` (BM25) | 22/26 (84.6%) / 15/26 (57.7%) | 14/26 (53.8%) / 4/26 (15.4%) | 3/26 (11.5%) |
| `hybrid_flat` (2048d) | 26/26 (100.0%) / 17/26 (65.4%) | 23/26 (88.5%) / 13/26 (50.0%) | 12/26 (46.2%) |
| `hybrid_structural` (2048d + Graph) | 26/26 (100.0%) / 18/26 (69.2%) | 23/26 (88.5%) / 15/26 (57.7%) | 13/26 (50.0%) |
| `adaptive` (0.20 BM25 / 0.80 Param2) | 24/26 (92.3%) / 17/26 (65.4%) | **25/26 (96.2%) / 19/26 (73.1%)** | **15/26 (57.7%)** |

### 4. Fair Reader Comparison (Identical Param2 + Graph + 2-Page Budget)

| Reader | `hybrid_flat` Hit@2 / AllEv@2 | `hybrid_structural` Hit@2 / AllEv@2 | `compressed512` Hit@2 / AllEv@2 | `adaptive` Hit@2 / AllEv@2 |
|---|---|---|---|---|
| **PyMuPDF** (digital text) | 96.2% / 65.4% | 96.2% / 69.2% (+3.8 pp) | 96.2% / 69.2% | 94.2% / 65.4% |
| **Tesseract OCR** | 90.4% / 59.6% | 90.4% / 63.5% (+3.8 pp) | 92.3% / 69.2% | 92.3% / 65.4% |
| **Patram 1.5–7B** | 94.2% / 57.7% | 94.2% / 63.5% (+5.8 pp) | 94.2% / 63.5% | 94.2% / 69.2% |

*Key scientific finding: On born-digital PDFs, cross-reference expansion improved AllEvidence@2 for **all three readers** (+3.8 to +5.8 pp), showing the structural graph mechanism is reader-agnostic.*

### 5. MMLongBench-Doc (2 complete documents, 33 pages, 19 queries, 11 answerable)

- `compressed512`: **Hit@2 = 90.9% (10/11)**, AllEv@2 = 36.4% (4/11), **Abstention F1 = 0.800**, Errors = **0**
- Other systems: Hit@2 = 72.7% (8/11), AllEv@2 = 36.4% (4/11), Abstention F1 = 0.750, Errors = **0**
- Strict EM = 0.0% (explained transparently in [`SUBMISSION_REPORT.md`](SUBMISSION_REPORT.md): entity title prefixes such as `"Rear Adm. (Ret.) Tim Ziemer"` vs `"Tim Ziemer"`, chart-reading errors, and a 5-page question exceeding the 2-page budget).

---

## Honest Limitations & What We Did Not Overclaim

1. **Header inheritance did not activate (`inherited_pages = 0`)**: Under our strict conservative rules, RBI Master Direction page 15 was extracted as an empty Markdown header row (`| | | | | |`) with `headers=[]`, `columns=0`, `section=None`, and `continued=False`. We report **no false inheritance claims**—the observed gains come from **explicit cross-reference graph linking (`total_links = 10`) + Param2 adaptive fusion**, not header inheritance.
2. **Small-sample uncertainty**: Family-level paired bootstrap 95% CIs (26 answerable families) for `hybrid_flat → hybrid_structural` are `[0.000, +0.135]` for AllEvidence@2 (mean `+0.058`) and `[0.000, +0.096]` for Strict Numeric Match (mean `+0.039`).
3. **Dev/test page overlap**: BharatCrossRef-v2's dev and test splits share 6 pages across the same 9 documents, so we report it transparently as a structured validation benchmark rather than a fully unseen document test set.

---

## Launch the 4-View Evidence Explorer UI

```bash
pip install -r requirements-ui.txt
python ui_app.py
```

Open `http://127.0.0.1:8000` (or the live deployment at https://linkpatram.onrender.com) to explore:
- **Ask**: Recorded evaluation replay with English/Tamil queries, answers, explicit `SUPPORTED`/`NOT_FOUND` status, and validated physical page citations.
- **Evidence**: Side-by-side rendered PDF page images with the resolved cross-reference graph link (`budget_speech_2025_26.pdf p12 → p34`, `rbi_msme_master_direction_2026.pdf p7 → p12`, etc.).
- **Compare**: Fixed 2-page budget comparison (`hybrid_flat` vs `hybrid_structural` vs `adaptive`).
- **Evaluation Lab**: Full V3 metrics, fair reader table, Tamil vs English breakdown, V2→V3 error reduction, and honest failure cases.

---

## Repository Contents

- `ui_app.py` — Hardened 4-view FastAPI Evidence Explorer (safe rendering, path/page validation, live PDF upload + recorded replay modes).
- `linkpatram.py` — Same-document anchor normalization and unambiguous cross-reference graph builder.
- `engine.py` — Structural enrichment, Param2/BGE-M3 encoder wrapper, hybrid/adaptive RRF, 512d compression, and graph expansion.
- `workflow.py` — Resumable ingestion, embedding, retrieval, visual answering, citation validation, and scoring CLI.
- `patram_reader.py` — Patram 1.5–7B multimodal adapter.
- `results/v3/` — Frozen V3 metrics, summaries, fair reader comparison, and full raw predictions (zero invented citations).
- `results/v2_frozen/` — Preserved V2 metrics and summary for transparent V2→V3 comparison.
- `SUBMISSION_REPORT.md` — Detailed research findings and failure analysis.
- `REPRODUCE.md` — Exact reproduction commands for CPU replay, UI launch, and GPU runs.
- `test_core.py`, `test_engine.py`, `test_parser.py`, `test_reliability.py`, `test_v4_header.py`, `test_verified_math.py`, `test_scripts.py` — 31 unit tests (`python -m pytest -q`).

## Models & Datasets
- [bharatgenai/Patram1.5-7B](https://huggingface.co/bharatgenai/Patram1.5-7B)
- [bharatgenai/Param2-Embedding-1.4B](https://huggingface.co/bharatgenai/Param2-Embedding-1.4B)
- [yubo2333/MMLongBench-Doc](https://huggingface.co/datasets/yubo2333/MMLongBench-Doc)
- Official Indian government PDFs (Union Budget 2025–26/2026–27, RBI MSME Master Direction 2026, PM-KISAN Guidelines).

Third-party models and documents retain their original licenses. Never commit `HF_TOKEN` or gated weights.
