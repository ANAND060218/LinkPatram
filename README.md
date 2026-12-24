# LinkPatram
Structure-aware document retrieval for Patram Innovision Track 2.

## Run in Kaggle
Import Kaggle.ipynb from this repository into Kaggle. The first code cell clones the project automatically. Enable Internet and T4 x2. Accept both BharatGen model access conditions and add HF_TOKEN to Kaggle Secrets. Run the cells in order.

The notebook prepares two complete MMLongBench documents, runs a CPU reader baseline, loads Patram for page extraction, unloads it, loads Param2 for indexing, unloads it, then reloads Patram for visual answers. Each stage is a subprocess so GPU memory is released at process exit.

## Implemented
- Full-document benchmark download with source hashes and deterministic corpus selection.
- PyMuPDF, Tesseract and Patram readers.
- Conservative header inheritance with document, adjacency, section, unit and column checks.
- Unambiguous same-document anchor resolution.
- BM25, Param2 or BGE-M3 embeddings, fixed and script-weighted fusion, 512-dimensional ablation.
- Same two-page budget across flat and structure-expanded retrieval.
- Patram visual answering, citation validation, explicit errors.
- Saved predictions, retrieval metrics, exact answer match and abstention F1.
- Evidence explorer and CPU tests.

## Validation status
CPU tests and document download have been run here. Gated Patram and Param2 model execution has NOT been verified. No GPU or model tokens were accessible in this workspace. The Patram adapter uses the standard Transformers multimodal chat-template interface. Its custom processor may require adaptation to the official examples. Kaggle failures are preserved and stop the relevant cell.

## Reproduce
Commands used in the notebook:
```bash
python prepare_benchmark.py --documents 2
python workflow.py ingest --reader pymupdf --pdfs data/mmlong/pdfs --out runs/pymupdf
python workflow.py retrieve --questions data/mmlong/questions.json --out runs/pymupdf
python workflow.py ingest --reader patram --pdfs data/mmlong/pdfs --out runs/patram
python workflow.py embed --questions data/mmlong/questions.json --out runs/patram
python workflow.py retrieve --questions data/mmlong/questions.json --out runs/patram
python workflow.py answer --pdfs data/mmlong/pdfs --out runs/patram
python workflow.py report --out runs/patram
python -m pytest -q
python app.py
```

Use separate output folders for different model revisions, readers and encoders. Set PATRAM_REVISION to a resolved model commit before inference. The notebook does this. Record environment.txt and manifest files with results.

## Evaluation limits
The default public subset is first two sorted document IDs, with complete PDFs and all associated questions. It is a small demonstration, not representative stratified evaluation. Evidence page indices are treated as 1-based and can be changed through --evidence-page-base. Validate this against the original benchmark before reporting results. Exact answer match is a strict local metric, not the benchmark's official score. Confidence intervals, manually validated Tamil/Hindi question families, official scoring and a 50-question independent Indian set remain outstanding.

No score or prize outcome is promised. Data access and labels are separate from performance evidence. The budget PDFs are source documents, not a custom labelled QA benchmark.

## Models and sources
- https://huggingface.co/bharatgenai/Patram1.5-7B
- https://huggingface.co/bharatgenai/Param2-Embedding-1.4B
- https://huggingface.co/datasets/yubo2333/MMLongBench-Doc
- https://www.indiabudget.gov.in/doc/eb/stat1.pdf
- https://www.indiabudget.gov.in/doc/eb/stat2a.pdf

Dataset source documents retain their original terms. Do not publish model tokens, gated weights or downloaded datasets without reviewing their licences.
