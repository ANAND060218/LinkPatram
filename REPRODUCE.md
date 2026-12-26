# Reproducing LinkPatram

## One-command evaluation

From the repository root, after installing `requirements-ui.txt`, run
`python run_evaluation.py`. This runs tests and recomputes V3/V4 metrics from
saved predictions. A JSON summary is written to `runs_evaluation/summary.json`.
This does not rerun the models.

For a fresh pipeline run, install `requirements.txt` on a GPU host, install the
Tesseract executable, enable Hugging Face model access and configure the
`HF_TOKEN` environment variable. Restore the frozen PDFs and question files in
`data/bharatcrossref_v2/` and `data/mmlong/` first. Run
`python run_evaluation.py --full-gpu`. This runs all V3 reader ingestion and
retrieval stages, Patram answering for both datasets, and the V4 GPU pipeline.
It can take hours. The current prompts differ from historical V3 prompts, so
fresh results may differ. V4 preparation needs internet access. Use
`--gpu` for the V4 GPU run alone after the archived checks. Run
`python run_evaluation.py --help` for output options.

This guide separates **instant CPU replay / UI launch** (no GPU or Hugging Face token required) from **full GPU reproduction** on Kaggle T4 × 2.

## 1. Environment Setup (CPU)

```bash
git clone https://github.com/ANAND060218/LinkPatram.git
cd LinkPatram
pip install -r requirements-ui.txt
```

## 2. Run Unit Tests

```bash
python -m pytest -q
```

## 3. Launch the 4-View Evidence Explorer UI (Recorded Replay + Live PDF Upload)

```bash
python ui_app.py
```

Open `http://127.0.0.1:8000`.
- **Recorded Replay** works immediately from `results/v3/` JSON files.
- If the BharatCrossRef-v2 PDFs are placed in `data/bharatcrossref_v2/pdfs/`, the **Evidence** view renders real side-by-side page images directly via PyMuPDF.
- **Live PDF Upload** parses any user-uploaded PDF locally with PyMuPDF + LinkPatram's cross-reference graph builder (no GPU required) so judges can inspect detected anchors and reference links on unfamiliar documents.

## 4. Verify V3 Metrics from Saved Predictions (CPU)

```bash
python audit_results.py --output results/audit_v3_local.json
```

Key output files in `results/v3/`:
- `summary_v3.json` — Overall V3 metrics, paired family-level 95% bootstrap CIs, language/category breakdowns, and timings.
- `fair_reader_comparison.json` — PyMuPDF vs Tesseract vs Patram under identical Param2 + Graph + 2-page budget.
- `bharatcrossref_patram/answers.json` — All 360 predictions (6 systems × 60 queries) with raw model outputs and validated citations.
- `mmlong_patram/answers.json` — All 114 predictions (6 systems × 19 queries) with raw model outputs and validated citations.

## 5. Full GPU Reproduction (Kaggle T4 × 2)

Install `requirements.txt` for model inference. The lightweight UI requirements
do not install model weights or the GPU stack. Prefer `Kaggle_V4_Unseen.ipynb` for
the new independent document test; it downloads pinned public sources and runs
each stage in a separate process. Use a new output directory after changing code,
labels or model revisions. Frozen V3 used its notebook-specific prompt; the V4
CLI shares its image-index citation approach but has a revised short-answer prompt,
so do not promise bit-for-bit reproduction of V3 generated answers.

Prerequisites:
- Accept access for [`bharatgenai/Patram1.5-7B`](https://huggingface.co/bharatgenai/Patram1.5-7B) and [`bharatgenai/Param2-Embedding-1.4B`](https://huggingface.co/bharatgenai/Param2-Embedding-1.4B).
- Add `HF_TOKEN` in Kaggle Secrets, enable **Internet**, and select **GPU T4 × 2**.

Stages (run sequentially as separate subprocesses to free VRAM between models):

```bash
# 1. Prepare public benchmark
python prepare_benchmark.py --documents 2

# 2. Ingest pages (Patram / PyMuPDF / Tesseract)
python workflow.py ingest --reader patram --pdfs data/bharatcrossref_v2/pdfs --out runs/bharatcrossref_patram
python workflow.py ingest --reader pymupdf --pdfs data/bharatcrossref_v2/pdfs --out runs/bharatcrossref_pymupdf
python workflow.py ingest --reader tesseract --pdfs data/bharatcrossref_v2/pdfs --out runs/bharatcrossref_tesseract

# 3. Embed with Param2-Embedding-1.4B (same encoder for all readers)
python workflow.py embed --questions data/bharatcrossref_v2/questions.json --out runs/bharatcrossref_patram --encoder bharatgenai/Param2-Embedding-1.4B

# 4. Fixed 2-page budget retrieval across all 6 systems
python workflow.py retrieve --questions data/bharatcrossref_v2/questions.json --out runs/bharatcrossref_patram

# 5. Grounded visual answering & scoring
python workflow.py answer --pdfs data/bharatcrossref_v2/pdfs --out runs/bharatcrossref_patram
python workflow.py report --out runs/bharatcrossref_patram
```

### Measured V3 Runtimes (Kaggle T4 × 2)
- Fair reader embedding (PyMuPDF / Tesseract): `114.7s` / `67.1s`
- Retrieval & report per reader: `~12s`
- V3 visual answering (deduplicated deterministic cache):
  - MMLongBench-Doc (114 rows): `374.3s` (~6 min)
  - BharatCrossRef-v2 (360 rows): `1,666.9s` (~28 min)
- Prior V2 full ingestion (132 Patram pages): `8,039.9s` (~2h 14m, cached & reused in V3)
