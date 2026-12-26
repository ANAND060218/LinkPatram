# Execution Status — V1, V2, V3 & V4 Unseen GPU Complete

All four Kaggle GPU/CPU iterations are finished and preserved:

1. **V1 (Baseline smoke run)** — Verified Patram 1.5–7B and Param2-Embedding-1.4B loading on Kaggle T4 × 2; fixed null-extraction parser crash with bounded retries and Markdown fallback.
2. **V2 (Full ingestion + initial eval, 4h 17m 38s on T4 × 2)** — Ingested 132 pages of BharatCrossRef-v2 + 33 pages of MMLongBench-Doc; ran all 6 retrieval systems across Patram, PyMuPDF, and Tesseract. Exposed citation format/printed-page errors (12–20 errors/system on BCR, 5–7 on MMLong). Preserved untouched in `results/v2_frozen/`.
3. **V3 (Focused repair + fair reader comparison, T4 × 2)** — Reused frozen V2 extractions (zero re-ingestion):
   - Replaced free-form page citations with deterministic 1-based `evidence_images` indices → **0 citation/JSON errors** across all 6 systems on both benchmarks.
   - Doubled BharatCrossRef-v2 `hybrid_structural` Exact Match: **30.8% (V2) → 63.5% (V3)**.
   - Cross-reference category (16 queries): `hybrid_flat` 50.0% → `hybrid_structural` **68.8%** → `adaptive` **87.5%** AllEvidence@2.
   - Tamil cross-lingual (26 answerable TA queries): `flat` 15.4% → `adaptive` **73.1%** AllEvidence@2 (96.2% Hit@2).
   - Completed fair reader comparison (PyMuPDF vs Tesseract vs Patram under identical Param2 + Graph + 2-page budget): graph expansion improved all three readers (+3.8 to +5.8 pp).
   - MMLongBench-Doc Abstention F1 reached **0.800** (`compressed512`, 90.9% Hit@2, 0 errors).
4. **V4 Unseen GPU Benchmark (`Kaggle_V4_Unseen.ipynb`, 1,107.5s on T4 × 2, commit `a8e2f5f`)** — Evaluated 14 frozen English questions over 20 pages from 2 unseen ISRO brochures (`aditya_l1.pdf`, `chandrayaan3.pdf`) under digital and 120-dpi rasterized (no text layer) conditions:
   - `raster_pymupdf` dropped to **41.7% Hit@2 / 25.0% AllEv@2**.
   - `raster_tesseract` and `digital_pymupdf` reached **100.0% AllEv@2** with hybrid retrieval.
   - `raster_patram` (`hybrid_flat`, `hybrid_structural`, `compressed512`) reached **100.0% Hit@2 & AllEv@2**, **91.7% Exact Match (11/12)**, **1.000 Abstention F1**, and **0 errors** across all 84 answer rows (`results/v4_unseen_gpu/`).
   - Only miss was `ISRO-12` (two-document arithmetic: `4835.7 kg` vs `5375.7 kg`).

## Verified Locally
- `results/v3/` and `results/v4_unseen_gpu/` contain clean JSON metrics, predictions, provenance, timings, and bootstrap CIs.
- `audit_results.py` confirms **474/474 V3 predictions** with **0 mismatches**.
- `ui_app.py` provides the redesigned 4-view Evidence Studio (Evidence desk, Compare methods, Evaluation notebook, Try your document).
- `LinkPatram_2Page_Report.pdf` is exported and verified at exactly 2 A4 pages.

## Remaining Limitations (Honestly Documented)
- Header inheritance did not trigger (`inherited_pages = 0`) in V3; isolated CPU V4 fix recovers 2 verified continuations (`headerless_continuation` BM25 Hit@2 50.0% → 62.5%).
- BharatCrossRef-v2 has 6 overlapping pages between dev and test splits; reported as a structured validation benchmark.
- MMLongBench strict EM is 0.0% due to title prefixes on entity names, chart-reading errors, and a 5-page question exceeding budget=2.
- Unseen ISRO brochures are synthetic 120-dpi rasterizations (not archival scans) and do not contain explicit cross-references; two-document arithmetic (`ISRO-12`) remains a failure mode without a calculator tool.
