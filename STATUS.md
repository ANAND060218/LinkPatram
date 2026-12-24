# Execution status
CPU run completed on 33 pages from two full MMLongBench documents and 19 questions. Eleven questions have evidence labels. Hit@2 was 8/11 and complete evidence retrieval was 4/11 for both flat and structural lexical retrieval. No improvement was observed in this small baseline. This is neither a Patram result nor a representative benchmark claim.

Five tests passed. Code compilation passed. Public document download and hashing passed.

Blocked externally:
- Browser-control tools are unavailable in the current ChatGPT session.
- Windows Desktop is not mounted in the execution environment.
- GitHub access restored. Project publication authorised by repository owner.
- Hugging Face tokens and GPU resources remain in Kaggle and are not accessible here.

Implemented, awaiting GPU verification:
Patram extraction, multi-image answering, Param2 indexing, BGE-M3 option, hybrid and adaptive fusion, compressed retrieval, cache checks, saved predictions and citation validation.

Remaining beyond the runnable workflow:
Human-verified 50-question Indian cross-reference dataset with matched translations, official benchmark scoring, statistically robust reporting and final submission video/report. The current small corpus is a reproducibility smoke test.

Do not put Hugging Face tokens or other secrets in source files or public outputs.
