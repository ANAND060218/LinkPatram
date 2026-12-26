# ISRO document-held-out evaluation, V4

Two public ISRO brochures, 20 full pages. These documents were not in the earlier
BharatCrossRef or MMLongBench runs. They may have been in model pretraining; no
claim of model-training novelty is made.

The labels were authored and visually checked against original page images on
2026-12-26, before running retrieval or Patram on this set. This is an
assistant-authored, small out-of-domain evaluation; independent human label
review is still recommended. Freeze questions and source hashes before inference.
Do not tune on these results and continue calling the set held-out.

14 English question families: 10 single-page lookups, 2 two-document comparisons,
2 missing-information controls. Both comparison questions require two distinct
documents. These are NOT explicit cross-reference tests. This set tests domain
transfer, numeric visual reading, and missing answers; it cannot establish a
cross-reference graph advantage.

`prepare_unseen.py` downloads checksum-pinned originals and creates image-only
120 dpi copies. The latter are **synthetic raster stress tests**, not genuine
archival scans. The PDF artwork and page ordering are unchanged. Both conditions
use the same labels. Do not pool paired conditions as independent samples.

Compare PyMuPDF on the originals, PyMuPDF on rasterized PDFs, Tesseract on
rasterized PDFs and Patram on rasterized PDFs with identical Param2 embeddings,
retrieval methods and k=2. A zero-text baseline can retrieve by tie order; its
nonzero retrieval scores are chance/tie artifacts, not successful reading.

All numeric labels retain units. Exact match remains the headline answer metric.
References and checksums are in `prepare_unseen.py`. Original documents retain
ISRO's rights; source files are downloaded at run time and not redistributed in
the repository. No source document is used for training.

Run `python prepare_unseen.py`, then `python run_unseen.py --gpu` on a configured
GPU host, or import `Kaggle_V4_Unseen.ipynb`. CPU-only preparation and PyMuPDF
retrieval: `python run_unseen.py --cpu`.
