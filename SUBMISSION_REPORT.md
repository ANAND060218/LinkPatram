# LinkPatram: Reference-Aware Multilingual Document Intelligence for Bharat

**Track 2 — Read, then retrieve | BharatGen Patram Innovision**  
*Connect the pages. Recover the context. Verify the answer.*

---

## Page 1 — Problem, Architecture & Method

### 1. The Missing-Context Problem
In Indian public finance and regulatory PDFs, answering a single question frequently requires **two non-adjacent pages**: a policy paragraph on page 12 points to *Annexure E* on page 34, or an RBI mandate on page 7 references *Annex I* on page 12. Standard RAG retrieves the two highest-scoring independent pages and routinely drops the referenced annexure—producing `NOT_FOUND` or hallucinated answers even when the model is capable of reading the page image.

### 2. Core Research Questions
- **RQ1 (Cross-Reference Recovery):** At a fixed 2-page budget, does resolving explicit same-document references improve complete evidence retrieval (`AllEvidence@2`) and grounded answer accuracy over flat hybrid retrieval?
- **RQ2 (Multilingual Access):** Can **Param2-Embedding-1.4B** with script-adaptive fusion retrieve English government PDF evidence for **Tamil** queries without translating documents?
- **RQ3 (Reader & Storage Efficiency):** Do structural graph gains transfer across readers (PyMuPDF, Tesseract, Patram), and can 512-dimensional truncated Param2 vectors retain retrieval quality at 75% lower raw vector storage?

### 3. System Architecture
```
Official PDFs (EN)
  ├─► Stage 1 (Offline Ingestion): Patram 1.5–7B page parsing (Markdown + structure)
  ├─► Cross-Reference Graph: Same-document anchor normalisation + unambiguous 1-hop edges
  │     (10 verified links on BharatCrossRef-v2; e.g., Budget Speech p7→p33, p12→p34; RBI p7→p12)
  ├─► Dual Indexing: BM25 lexical + Param2-Embedding-1.4B (2048d & truncated 512d)
  │
  └─► Stage 2 (Online QA, Fixed 2-Page Budget):
        EN / TA Query ─► Script-Adaptive RRF (w_bm25 = 0.20 for Indic, 0.75 numeric, 0.50 default)
                      ─► 1-Hop Graph Expansion (replaces rank-2 with linked target page)
                      ─► Patram 1.5–7B Multi-Image Visual QA (deterministic 1-based evidence_images)
                      ─► Strict Citation Validator (rejects missing/out-of-range indices → ERROR)
```

### 4. Key Engineering Fix: V2 → V3 Citation Repair
Our Version 2 audit discovered why initial Exact Match appeared low (30.8%) with 12–20 errors/system: Patram correctly read the **printed page number** visible on the image (e.g., `29` on `budget_speech_2025_26.pdf` physical PDF page `33`), or emitted dict keys (`{"filename": ..., "physical_page_number": ...}`) instead of `[doc, page]`.  
In **Version 3**, we numbered the supplied images (`Image 1`, `Image 2`) and required `evidence_images: [1]` mapped deterministically back to `[doc, physical_page]`—still strictly rejecting missing or out-of-range indices. Result: **0 citation/JSON errors across all 474 rows on both benchmarks**, lifting `hybrid_structural` Exact Match from **30.8% → 63.5%**.

### 5. Concrete Cross-Reference Recovery Examples (V3)
| Case | Document & Jump | `hybrid_flat` (2 pages) | `hybrid_structural` / `adaptive` (2 pages) |
|---|---|---|---|
| **English** (`BCR-XR-07-en`) | `rbi_msme_master_direction_2026.pdf` **p7 → p12** (Annex I) | `[p7, p6]` → `NOT_FOUND` ❌ | `[p7, p12]` → **`₹ Crore`** (`SUPPORTED`) ✅ |
| **Tamil** (`BCR-XR-04-ta`) | `budget_speech_2025_26.pdf` **p12 → p34** (Annexure E, 22-page jump) | `[p12, p41]` → `"small, medium and large industries"` ❌ | `[p12, p34]` → **`"5"`** (`SUPPORTED`) ✅ |
| **Tamil** (`BCR-XR-01-ta`) | `budget_speech_2025_26.pdf` **p7 → p33** (Annexure A, 26-page jump) | `[p15, key_to_budget p9]` → `NOT_FOUND` ❌ | `[p7, p33]` (`adaptive`) → **`"4"`** (`SUPPORTED`) ✅ |

---

## Page 2 — Experimental Results, Failure Analysis & Limitations

### 1. BharatCrossRef-v2 Overall (60 queries: 30 EN–TA pairs, 52 answerable, 8 unanswerable; 132 pages)
| System | Hit@2 | AllEv@2 | Exact Match | Strict Num | Abstention F1 | Errors |
|---|---|---|---|---|---|---|
| `flat` (BM25) | 36/52 (69.2%) | 19/52 (36.5%) | 17/52 (32.7%) | 17/52 (32.7%) | 0.412 | 0 |
| `structural` (BM25 + Graph) | 36/52 (69.2%) | 20/52 (38.5%) | 18/52 (34.6%) | 18/52 (34.6%) | 0.424 | 0 |
| `hybrid_flat` (Param2 2048d) | 49/52 (94.2%) | 30/52 (57.7%) | 31/52 (59.6%) | 31/52 (59.6%) | 0.545 | 0 |
| `hybrid_structural` (2048d + Graph) | 49/52 (94.2%) | 33/52 (63.5%) | **33/52 (63.5%)** | **33/52 (63.5%)** | 0.571 | 0 |
| `compressed512` (512d + Graph) | 49/52 (94.2%) | 33/52 (63.5%) | 32/52 (61.5%) | 32/52 (61.5%) | 0.545 | 0 |
| `adaptive` (Script-Weighted + Graph) | 49/52 (94.2%) | **36/52 (69.2%)** | 32/52 (61.5%) | 32/52 (61.5%) | **0.600** | 0 |

*Paired family-level 95% bootstrap CIs (26 answerable families, 2000 resamples):* `hybrid_flat → hybrid_structural` gives mean **+5.8 pp** AllEv@2 (`[0.0, +13.5]`) and **+3.9 pp** Strict Num (`[0.0, +9.6]`).

### 2. Category Breakdown (`cross_reference`, n=16) & Language Breakdown (26 EN / 26 TA answerable)
- **Cross-reference (`n=16`, 8 EN + 8 TA families):** `flat` 6/16 (37.5%) → `hybrid_flat` 8/16 (50.0%) → `hybrid_structural` **11/16 (68.8%, +18.8 pp)** → `adaptive` **14/16 (87.5%, +37.5 pp)** AllEv@2 (Strict Num: 68.8% → 81.2% → **87.5%**).
- **Tamil cross-lingual (`n=26` answerable):** `flat` Hit@2 53.8% / AllEv@2 15.4% (SN 11.5%) → `hybrid_flat` 88.5% / 50.0% (SN 46.2%) → `hybrid_structural` 88.5% / 57.7% (SN 50.0%) → `adaptive` **96.2% / 73.1% (SN 57.7%)**, outperforming English AllEv@2 (65.4%) on this paired set.

### 3. Fair Reader Comparison (Identical Param2 + Graph + 2-Page Budget)
| Reader | `hybrid_flat` Hit@2 / AllEv@2 | `hybrid_structural` Hit@2 / AllEv@2 | `compressed512` Hit@2 / AllEv@2 | `adaptive` Hit@2 / AllEv@2 |
|---|---|---|---|---|
| PyMuPDF | 96.2% / 65.4% | 96.2% / 69.2% (+3.8 pp) | 96.2% / 69.2% | 94.2% / 65.4% |
| Tesseract OCR | 90.4% / 59.6% | 90.4% / 63.5% (+3.8 pp) | 92.3% / 69.2% | 92.3% / 65.4% |
| Patram 1.5–7B | 94.2% / 57.7% | 94.2% / 63.5% (+5.8 pp) | 94.2% / 63.5% | 94.2% / 69.2% |

Graph expansion improved `AllEvidence@2` across **every reader**, confirming that reference-aware linking is reader-agnostic. Raw vector storage at `512d` drops by 75% with identical aggregate retrieval on Patram (`63.5%` AllEv@2) and higher Hit@2 on MMLongBench (`72.7% → 90.9%`).

### 4. MMLongBench-Doc (2 full PDFs, 33 pages, 19 queries, 11 answerable)
`compressed512` achieved **Hit@2 = 90.9% (10/11)**, AllEv@2 = 36.4% (4/11), **Abstention F1 = 0.800**, and **0 errors**. Strict EM was `0.0%` due to three concrete failure modes: (1) honorific/title prefixes (`"Rear Adm. (Ret.) Tim Ziemer"` vs `"Tim Ziemer"`, and all 3 names in `MML-234`), (2) chart-reading errors (`MML-210` predicted `18` vs `21%`, `MML-212` `48` vs `92%`), and (3) multi-page budget ceiling (`MML-235` requires 5 pages at `k=2`).

### 5. Honest Limitations & Future Work
1. **Header inheritance did not activate (`inherited_pages = 0`):** On `rbi_msme_master_direction_2026.pdf` p14→p15, Patram emitted an empty header row (`| | | | | |`) with `columns=0`, `section=None`, and `continued=False`. Conservative rules prevented false inheritance but missed this continuation. We attribute gains solely to **cross-reference linking + Param2 adaptive fusion**.
2. **Dev/test overlap & sample size:** Six pages overlapped between BharatCrossRef-v2's dev and test splits; results should be interpreted as a structured validation study on official Indian documents. Expanding to 15+ fully unseen documents (including scanned Gazettes where Patram outperforms digital PDF text extractors) is the top next step.
3. **Two-source arithmetic:** `two_source_comparison` achieved 75.0% AllEv@2 but only 12.5–25.0% Strict Num because Patram must compute differences across two images without a calculator tool.

**Reproduction & Code:** `https://github.com/ANAND060218/LinkPatram` | UI: `python ui_app.py` | Tests: `python -m pytest -q`
