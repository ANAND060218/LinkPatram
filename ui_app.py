"""Hardened 4-view LinkPatram Evidence Explorer UI (FastAPI + PyMuPDF).

Views:
  1. Ask        — Recorded Replay of V3 predictions (EN/TA, status, citations)
  2. Evidence   — Side-by-side PDF page images + detected graph link badge
  3. Compare    — Fixed 2-page budget: hybrid_flat vs hybrid_structural vs adaptive
  4. Evaluation — Real V3 metrics, fair reader table, V2->V3 delta & Live PDF Upload

Run:
    python ui_app.py
Then open http://127.0.0.1:8000
"""
from __future__ import annotations

import json
import os
import re
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import pymupdf
from fastapi import FastAPI, File, HTTPException, Query, UploadFile
from fastapi.responses import HTMLResponse, JSONResponse, Response
from fastapi.staticfiles import StaticFiles

from linkpatram import graph as build_graph

ROOT = Path(__file__).resolve().parent
RESULTS_V3 = ROOT / "results" / "v3"
if not RESULTS_V3.exists():
    RESULTS_V3 = ROOT / "runs_v3"

RESULTS_V2 = ROOT / "results" / "v2_frozen"
if not RESULTS_V2.exists():
    RESULTS_V2 = ROOT / "runs_v2_frozen"

PDF_DIRS: Dict[str, Path] = {
    "bcr": ROOT / "data" / "bharatcrossref_v2" / "pdfs",
    "mmlong": ROOT / "data" / "mmlong" / "pdfs",
}

SYSTEM_ORDER = [
    "flat",
    "structural",
    "hybrid_flat",
    "hybrid_structural",
    "compressed512",
    "adaptive",
]

app = FastAPI(title="LinkPatram Evidence Explorer", version="3.0")
app.mount("/static", StaticFiles(directory=ROOT / "static"), name="static")


def _load_json(path: Path, default):
    if not path.exists():
        return default
    return json.loads(path.read_text(encoding="utf-8"))


def _safe_pdf_path(dataset: str, filename: str) -> Path:
    if dataset not in PDF_DIRS:
        raise HTTPException(status_code=400, detail="Invalid dataset key")
    if "/" in filename or "\\" in filename or ".." in filename or not filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Invalid PDF filename")
    base = PDF_DIRS[dataset].resolve()
    target = (base / filename).resolve()
    if target.parent != base or not target.exists():
        raise HTTPException(status_code=404, detail=f"PDF not found locally: {filename}")
    return target


def _load_bcr_bundle():
    q_path = ROOT / "results" / "bharatcrossref_v2_questions.json"
    if not q_path.exists():
        q_path = ROOT / "data" / "bharatcrossref_v2" / "questions.json"
    questions = _load_json(q_path, [])
    answers = _load_json(RESULTS_V3 / "bharatcrossref_patram" / "answers.json", [])
    summary = _load_json(RESULTS_V3 / "summary_v3.json", {})
    v2_summary = _load_json(RESULTS_V2 / "summary_tables.json", {})
    v2_metrics = _load_json(RESULTS_V2 / "bharatcrossref_patram" / "metrics.json", {})

    # Load graph links from Patram pages.json when available
    links_map: Dict[str, List[List]] = {}
    pages_candidates = [
        ROOT / "results" / "v3" / "graph_pages.json",
        ROOT / "runs_v2_frozen" / "bharatcrossref_patram" / "pages.json",
        ROOT / "runs_v3" / "fair_patram" / "pages.json",
    ]
    for pc in pages_candidates:
        if pc.exists():
            for p in _load_json(pc, []):
                key = f"{p['doc']}:{p['page']}"
                if p.get("links"):
                    links_map[key] = p["links"]
            break

    return questions, answers, summary, v2_summary, v2_metrics, links_map


@app.get("/api/bootstrap")
def api_bootstrap():
    questions, answers, summary, v2_summary, v2_metrics, links_map = _load_bcr_bundle()
    q_meta = {q["id"]: q for q in questions}

    by_id: Dict[str, Dict[str, dict]] = {}
    for row in answers:
        by_id.setdefault(row["id"], {})[row["system"]] = row

    enriched_questions = []
    for q in questions:
        qid = q["id"]
        sys_rows = by_id.get(qid, {})
        hf = sys_rows.get("hybrid_flat", {})
        hs = sys_rows.get("hybrid_structural", {})
        ad = sys_rows.get("adaptive", {})
        gold_set = {tuple(x) for x in q.get("required_evidence", [])}
        hf_ok = bool(gold_set) and gold_set <= {tuple(x) for x in hf.get("retrieved", [])}
        hs_ok = bool(gold_set) and gold_set <= {tuple(x) for x in hs.get("retrieved", [])}
        ad_ok = bool(gold_set) and gold_set <= {tuple(x) for x in ad.get("retrieved", [])}
        enriched_questions.append({
            **q,
            "is_graph_recovery": (not hf_ok) and (hs_ok or ad_ok),
            "systems": sys_rows,
        })

    # Also expose MMLongBench rows for completeness
    mml_answers = _load_json(RESULTS_V3 / "mmlong_patram" / "answers.json", [])

    pdfs_available = {
        k: v.exists() and any(v.glob("*.pdf")) for k, v in PDF_DIRS.items()
    }

    return JSONResponse({
        "mode": "RECORDED_REPLAY_V3",
        "systems": SYSTEM_ORDER,
        "questions": enriched_questions,
        "summary_v3": summary,
        "summary_v4": _load_json(ROOT / "results/v4_unseen_gpu/summary.json", {}),
        "v2_bcr_metrics": v2_metrics,
        "links_map": links_map,
        "mmlong_count": len({r["id"] for r in mml_answers}),
        "pdfs_available": pdfs_available,
        "hero_ids": ["BCR-XR-07-en", "BCR-XR-04-ta", "BCR-XR-01-ta", "BCR-UA-01-en"],
    })


@app.get("/api/page_image")
def api_page_image(
    dataset: str = Query("bcr"),
    doc: str = Query(...),
    page: int = Query(..., ge=1),
    dpi: int = Query(130, ge=72, le=200),
):
    pdf_path = _safe_pdf_path(dataset, doc)
    with pymupdf.open(pdf_path) as d:
        if page < 1 or page > d.page_count:
            raise HTTPException(
                status_code=400,
                detail=f"Page {page} out of bounds for {doc} (1..{d.page_count})",
            )
        pix = d[page - 1].get_pixmap(dpi=dpi, colorspace=pymupdf.csRGB)
        img_bytes = pix.tobytes("png")
    return Response(content=img_bytes, media_type="image/png", headers={"Cache-Control": "public, max-age=3600"})


@app.post("/api/live/analyze_pdf")
async def api_live_analyze_pdf(file: UploadFile = File(...), question: str = Query("")):
    """Live CPU-only PDF analyzer using PyMuPDF + LinkPatram cross-reference graph."""
    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Please upload a .pdf file.")
    raw = await file.read(25 * 1024 * 1024 + 1)
    if len(raw) > 25 * 1024 * 1024:
        raise HTTPException(status_code=413, detail="PDF exceeds 25 MB limit.")
    if not raw.startswith(b"%PDF"):
        raise HTTPException(status_code=400, detail="Uploaded file is not a valid PDF.")

    safe_name = re.sub(r"[^A-Za-z0-9._-]", "_", Path(file.filename).name)
    pages = []
    try:
        d = pymupdf.open(stream=raw, filetype="pdf")
    except Exception:
        raise HTTPException(status_code=400, detail="This PDF could not be opened.")
    with d:
        if d.needs_pass:
            raise HTTPException(status_code=400, detail="Please upload an unlocked PDF.")
        total_pages = d.page_count
        max_pages = min(d.page_count, 80)
        for i in range(max_pages):
            pages.append({
                "doc": safe_name,
                "page": i + 1,
                "text": d[i].get_text() or "",
                "reader": "pymupdf",
            })

    edges = build_graph(pages)
    edge_list = [
        {"from_doc": src[0], "from_page": src[1], "to_doc": tgt[0], "to_page": tgt[1], "jump": abs(tgt[1] - src[1])}
        for src, tgts in sorted(edges.items())
        for tgt in sorted(tgts)
    ]

    # Simple keyword/BM25-free overlap ranking for live CPU preview (works without rank_bm25)
    matches = []
    if question.strip():
        q_toks = set(re.findall(r"\w+", question.lower()))
        scored = []
        for p in pages:
            p_toks = re.findall(r"\w+", p["text"].lower())
            overlap = sum(1 for t in p_toks if t in q_toks)
            uniq = len(q_toks & set(p_toks))
            scored.append((uniq * 10 + overlap, p["page"], p["text"][:320].replace("\n", " ")))
        scored.sort(key=lambda x: (-x[0], x[1]))
        top1_page = scored[0][1] if scored else None
        linked = [e["to_page"] for e in edge_list if e["from_page"] == top1_page]
        for sc, pg, snip in [r for r in scored if r[0] > 0][:3]:
            matches.append({"page": pg, "score": sc, "snippet": snip, "linked_targets": [e["to_page"] for e in edge_list if e["from_page"] == pg]})

    return JSONResponse({
        "mode": "LIVE_CPU_PYMUPDF",
        "filename": safe_name,
        "page_count_total": total_pages,
        "pages_analyzed": len(pages),
        "truncated": total_pages > len(pages),
        "text_characters": sum(len(p["text"].strip()) for p in pages),
        "edges_found": len(edge_list),
        "edges": edge_list[:50],
        "top_matches": matches,
        "note": "Live upload uses PyMuPDF + LinkPatram cross-reference graph on CPU (no GPU/Patram inference required).",
    })


@app.get("/", response_class=HTMLResponse)
def index():
    return HTMLResponse(content=(ROOT / "static" / "index.html").read_text(encoding="utf-8"))


if __name__ == "__main__":
    import uvicorn
    host = os.getenv("HOST", "127.0.0.1")
    port = int(os.getenv("PORT", "8000"))
    uvicorn.run("ui_app:app", host=host, port=port, reload=False)
