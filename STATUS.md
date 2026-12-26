# Execution Status — Version 3 Complete

All three Kaggle GPU/CPU iterations are finished and preserved:

1. **V1 (Baseline smoke run)** — Verified Patram 1.5–7B and Param2-Embedding-1.4B loading on Kaggle T4 × 2; fixed null-extraction parser crash with bounded retries and Markdown fallback.
2. **V2 (Full ingestion + initial eval, 4h 17m 38s on T4 × 2)** — Ingested 132 pages of BharatCrossRef-v2 + 33 pages of MMLongBench-Doc; ran all 6 retrieval systems across Patram, PyMuPDF, and Tesseract. Exposed citation format/printed-page errors (12–20 errors/system on BCR, 5–7 on MMLong). Preserved untouched in `results/v2_frozen/`.
3. **V3 (Focused repair + fair reader comparison, T4 × 2)** — Reused frozen V2 extractions (zero re-ingestion):
   - Replaced free-form page citations with deterministic 1-based `evidence_images` indices → **0 citation/JSON errors** across all 6 systems on both benchmarks.
   - Doubled BharatCrossRef-v2 `hybrid_structural` Exact Match: **30.8% (V2) → 63.5% (V3)**.
   - Cross-reference category (16 queries): `hybrid_flat` 50.0% → `hybrid_structural` **68.8%** → `adaptive` **87.5%** AllEvidence@2.
   - Tamil cross-lingual (26 answerable TA queries): `flat` 15.4% → `adaptive` **73.1%** AllEvidence@2 (96.2% Hit@2).
   - Completed fair reader comparison (PyMuPDF vs Tesseract vs Patram under identical Param2 + Graph + 2-page budget): graph expansion improved all three readers (+3.8 to +5.8 pp).
   - MMLongBench-Doc Abstention F1 reached **0.800** (`compressed512`, 90.9% Hit@2, 0 errors).

## Verified Locally
- `results/v3/` contains clean JSON metrics, predictions, fair reader table, and bootstrap CIs.
- `ui_app.py` provides the hardened 4-view Split-Screen Evidence Explorer (Ask, Evidence, Compare, Evaluation Lab).
- `SUBMISSION_REPORT.md` and `REPRODUCE.md` ready for PDF export and judge reproduction.

## Remaining Limitations (Honestly Documented)
- Header inheritance did not trigger (`inherited_pages = 0`) on `rbi_msme_master_direction_2026.pdf` p14→p15 under conservative rules.
- BharatCrossRef-v2 has 6 overlapping pages between dev and test splits; reported as a structured validation benchmark.
- MMLongBench strict EM is 0.0% due to title prefixes on entity names, chart-reading errors, and a 5-page question exceeding budget=2.
