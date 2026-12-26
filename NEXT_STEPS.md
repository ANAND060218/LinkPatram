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
  from tie ordering with no extracted text. This is retrieval only, not answer accuracy.
- Separate GPU notebook and one-command runner; no old notebook input needed.

## Next actions, in order

1. Import `Kaggle_V4_Unseen.ipynb` into a NEW Kaggle notebook. Select T4 x2,
   Internet ON, and enable the existing HF_TOKEN secret. Run all; preserve output
   and download `LinkPatram-V4-Unseen-results.zip`. GPU results are pending until
   the saved run actually completes. Inspect errors and publish results even if weak.
2. Have a human review the 14 labels and the two missing-answer controls. Record
   any correction before further inference; if results have been inspected, label
   a corrected rerun as development rather than silently replacing held-out results.
3. Record a video under 3 minutes: problem (20s), RBI page 7 -> 12 baseline vs graph
   (45s), Tamil page 12 -> 34 (35s), abstention + new upload (35s), evaluation and
   limitations (30s), reproduction and impact (15s). Use the live studio, not slides alone.
4. Export a write-up of at most two pages. Include the strongest verified gain,
   fixed budget, baselines, small-sample limits, zero MMLongBench EM, and new GPU
   results only after verification. `SUBMISSION_REPORT.md` is a long source draft,
   not a verified two-page PDF.
5. Test the public repository from a fresh checkout, confirm video/repository links
   are accessible, and submit on HackerEarth before its displayed deadline.

## Best route to stronger judging

Prioritize reproducible unseen results and a genuine Patram-backed new-document
answering demonstration. The local upload view is CPU analysis, not live Patram QA.
The V4 notebook supplies the full model pipeline; showing its completed run and
raw evidence is more valuable than adding cosmetic features. The new brochures
do not contain the explicit references needed to test the core graph claim; retain
the existing graph ablation and disclose that limitation. Broader independently
labelled reference-rich documents remain future work.
