# V4 Held-Out Scanned Indian PDF / Gazette Evaluation Kit

This folder is **strictly isolated from frozen V2 and V3 results**. It tests two targeted improvements in a single ~20-minute Kaggle T4 × 2 run:

1. **Empty-Markdown-Header Continuation Fix (`v4_header_fix.py`)**
   - Reuses frozen V2 Patram extractions (`runs_v2_frozen/bharatcrossref_patram/pages.json`).
   - Recovers missing column headers on pages starting with an empty Markdown header row (`| | | | | |`) when adjacent to a matching-column table.
   - Re-embeds with `Param2-Embedding-1.4B` (~30s) and measures exact `headerless_continuation` and overall `AllEvidence@2` deltas.

2. **Unseen Scanned Indian PDFs / Gazettes Benchmark (10–15 questions)**
   - Download 2–3 **scanned** Indian PDFs (no digital text layer) from:
     - Official eGazette: https://egazette.gov.in
     - Historical Gazette of India (Internet Archive): https://archive.org (search `"The Gazette of India"`, download PDF)
   - Place them in `data/v4_scanned/pdfs/` (or upload as a small Kaggle Dataset named `v4-scanned-pdfs`).
   - Verify with PyMuPDF that `avg_chars_per_page < 50` (truly scanned — `Kaggle_V4_Scanned_HeaderFix.ipynb` checks and prints this automatically!).
   - Fill 10–15 verified questions in `questions_template.json` (include single-page, cross-reference, continuation, and 2 unanswerable controls).

## What This Proves
- On **born-digital PDFs** (BharatCrossRef-v2), PyMuPDF text extraction matched Patram on retrieval alone, and graph expansion helped all readers (+3.8 to +5.8 pp).
- On **scanned PDFs** (this V4 set), PyMuPDF has near-zero text — directly testing whether **Patram 1.5–7B** outperforms both PyMuPDF and Tesseract OCR under the identical `Param2-Embedding-1.4B` + Graph + 2-page budget.
