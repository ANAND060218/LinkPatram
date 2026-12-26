# Submission finish line

Official rules: https://bharatgen.hackerearth.com/ (checked 2026-12-26).
Rubric: evaluation 25, results 25, Patram use 20, problem/impact 15, demo/docs 15.
The five innovation awards and five execution awards are INR 10,000 each.
A functioning run does not automatically qualify for an award. A 90+ judging score
cannot be inferred from retrieval accuracy or guaranteed in advance.

## Ready now

- V3 artifact audit: 474 predictions, no headline metric or raw citation mapping mismatches.
- 23 local tests pass, including UI endpoints, PDF validation and citation handling.
- Redesigned Evidence Studio with original PDF inspection and honest mode labels.
- 14 frozen unseen questions, 2 ISRO brochures, 20 pages, source SHA-256 checks.
- CPU unseen run: original-PDF BM25 AllEvidence@2 11/12; rasterized PDF 3/12
  from tie ordering with no extracted text.
- **V4 unseen GPU run COMPLETE** (`1,107.51s`, T4 x2, commit `a8e2f5f`):
  `raster_pymupdf` 41.7% Hit@2 / 25.0% AllEv@2; `raster_tesseract` 100.0% AllEv@2;
  `raster_patram` (`hybrid_flat`, `hybrid_structural`, `compressed512`) **100.0%
  Hit@2 & AllEv@2, 91.7% EM (11/12), 1.000 Abstention F1, 0 errors** across 84 rows.
  Saved in `results/v4_unseen_gpu/`.
- `LinkPatram_2Page_Report.pdf` built and updated with verified V3 + V4 GPU results.

## Remaining final actions (in order)

1. **DONE:** `Kaggle_V4_Unseen.ipynb` GPU run finished and archived in `results/v4_unseen_gpu/`.
2. Have a human quickly review the 14 ISRO labels and the 2 missing-answer controls.
3. Record a video under 3 minutes: problem (20s), RBI page 7 -> 12 baseline vs graph
   (45s), Tamil page 12 -> 34 (35s), abstention + live upload (35s), V3/V4 results &
   limitations (30s), reproduction and impact (15s). Use the live studio, not slides alone.
4. Submit **GitHub URL + video link + `LinkPatram_2Page_Report.pdf`** on HackerEarth
   before the displayed deadline (do NOT put `http://127.0.0.1` as a public URL).

## Best route to stronger judging

Prioritize reproducible unseen results and a genuine Patram-backed new-document
answering demonstration. The local upload view is CPU analysis, not live Patram QA.
The V4 notebook supplies the full model pipeline; showing its completed run and
raw evidence is more valuable than adding cosmetic features. The new brochures
do not contain the explicit references needed to test the core graph claim; retain
the existing graph ablation and disclose that limitation. Broader independently
labelled reference-rich documents remain future work.
