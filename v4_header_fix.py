"""Clean V4 empty-Markdown-header continuation fix (isolated from frozen V2/V3).

Fixes the real failure mode observed on frozen Patram extractions:
when a continuation page begins with an empty Markdown header row
(e.g., `| | | | | |` followed by `|---|---|---|---|---|`),
strictly inherit headers from the adjacent previous page ONLY when:
  1. Same document, strictly adjacent page (p-1 -> p)
  2. Current page has NO non-empty headers of its own
  3. Current page starts with an empty Markdown header + separator row
  4. Active non-empty table headers exist on origin page with matching
     non-empty column count (ignoring trailing empty padding columns)
  5. Positive row continuity or explicit continuation, with compatible metadata

Never modifies frozen V2/V3 files.
"""
from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Dict, List, Optional, Tuple


def _strip_fence_lines(text: str) -> List[str]:
    return [
        ln.strip()
        for ln in (text or "").splitlines()
        if ln.strip() and not ln.strip().startswith("```")
    ]


def _split_row(line: str) -> List[str]:
    s = line.strip()
    if not (s.startswith("|") and s.endswith("|")):
        return []
    return [c.strip() for c in s.strip("|").split("|")]


def _is_sep_row(line: str) -> bool:
    cells = _split_row(line)
    return len(cells) >= 2 and all(re.fullmatch(r":?-{2,}:?", c) for c in cells)


def _is_empty_header_row(line: str) -> bool:
    cells = _split_row(line)
    return len(cells) >= 2 and all(c == "" for c in cells)


def _effective_col_count(cells: List[str]) -> int:
    """Count columns excluding trailing empty padding cells."""
    trimmed = list(cells)
    while trimmed and trimmed[-1] == "":
        trimmed.pop()
    return len(trimmed)


def extract_leading_empty_table(text: str) -> Optional[Dict]:
    """Detect if page begins with an empty Markdown header row + separator."""
    lines = _strip_fence_lines(text)
    for i in range(min(3, max(0, len(lines) - 1))):
        if _is_empty_header_row(lines[i]) and _is_sep_row(lines[i + 1]):
            raw_cols = len(_split_row(lines[i]))
            sep_cols = len(_split_row(lines[i + 1]))
            if raw_cols != sep_cols:
                continue
            first_data = _split_row(lines[i + 2]) if i + 2 < len(lines) else []
            eff_cols = _effective_col_count(first_data) if first_data else raw_cols
            first_num = None
            if first_data:
                m = re.match(r"^(\d+)\.?$", first_data[0].strip())
                if m:
                    first_num = int(m.group(1))
            return {
                "raw_cols": raw_cols,
                "effective_cols": eff_cols,
                "first_row_num": first_num,
                "first_data_preview": lines[i + 2][:120] if i + 2 < len(lines) else "",
            }
    return None


def extract_last_markdown_table_headers(text: str) -> Tuple[List[str], int, Optional[int]]:
    """Return (headers, col_count, last_row_num) of the last non-empty table on page."""
    lines = _strip_fence_lines(text)
    headers: List[str] = []
    cols = 0
    last_num: Optional[int] = None
    for i in range(len(lines) - 1):
        if lines[i].startswith("|") and not _is_empty_header_row(lines[i]) and _is_sep_row(lines[i + 1]):
            cand = _split_row(lines[i])
            if len(cand) == len(_split_row(lines[i + 1])) and any(cand):
                headers = cand
                cols = _effective_col_count(cand)
                last_num = None
                for j in range(i + 2, len(lines)):
                    if not lines[j].startswith("|"):
                        break
                    r_cells = _split_row(lines[j])
                    if r_cells:
                        m = re.match(r"^(\d+)\.?$", r_cells[0].strip())
                        if m:
                            last_num = int(m.group(1))
    return headers, cols, last_num


def enrich_v4(pages: List[Dict]) -> Tuple[List[Dict], List[Dict]]:
    """Return (enriched_pages_copy, audit_events) without mutating input."""
    from linkpatram import graph as build_graph

    result: List[Dict] = []
    events: List[Dict] = []
    previous: Optional[Dict] = None
    origin: Optional[Dict] = None
    origin_headers: List[str] = []
    origin_cols = 0
    last_row_num: Optional[int] = None

    sorted_pages = sorted(pages, key=lambda p: (p["doc"], int(p["page"])))
    for src in sorted_pages:
        p = json.loads(json.dumps(src))  # deep copy
        p["links"] = []
        p["enriched_v4"] = p.get("text", "")
        p["inherited_from_v4"] = None

        # 1. Check for explicit headers (JSON field first, then Markdown table)
        md_hdrs, md_cols, md_last_num = extract_last_markdown_table_headers(p.get("text", ""))
        explicit_hdrs = p.get("headers") or []
        if explicit_hdrs and any(h.strip() for h in explicit_hdrs):
            origin = p
            origin_headers = list(explicit_hdrs)
            origin_cols = int(p.get("columns") or _effective_col_count(explicit_hdrs))
            last_row_num = md_last_num
        elif md_hdrs:
            origin = p
            origin_headers = md_hdrs
            origin_cols = md_cols
            last_row_num = md_last_num
        else:
            lead = extract_leading_empty_table(p.get("text", ""))
            adjacent = (
                previous is not None
                and origin is not None
                and previous["doc"] == p["doc"]
                and int(previous["page"]) == int(p["page"]) - 1
            )
            col_ok = (
                lead is not None
                and origin_cols >= 2
                and (lead["raw_cols"] == origin_cols or lead["effective_cols"] == origin_cols)
            )
            row_cont = bool(lead and (
                    last_row_num is not None
                    and lead["first_row_num"] is not None
                    and lead["first_row_num"] == last_row_num + 1
                ))
            compatible = bool(origin) and all(
                not p.get(key) or not origin.get(key) or p[key] == origin[key]
                for key in ("section", "unit")
            )
            positive = row_cont or (p.get("continued") is True and bool(p.get("section"))
                                    and p.get("section") == (origin or {}).get("section"))
            if adjacent and lead is not None and col_ok and origin_headers and compatible and positive and not p.get("new_table"):
                # Inject inherited header context with explicit provenance
                header_banner = (
                    f"[Inherited table headers from page {origin['page']} "
                    f"(doc={origin['doc']}, cols={origin_cols}, row_seq={row_cont})]: "
                    + " | ".join(origin_headers)
                    + "\n"
                )
                p["enriched_v4"] = header_banner + p.get("text", "")
                p["inherited_from_v4"] = [origin["doc"], int(origin["page"])]
                p["links"].append([origin["doc"], int(origin["page"])])
                events.append({
                    "doc": p["doc"],
                    "page": int(p["page"]),
                    "origin_page": int(origin["page"]),
                    "inherited_headers": origin_headers,
                    "origin_cols": origin_cols,
                    "curr_raw_cols": lead["raw_cols"],
                    "curr_effective_cols": lead["effective_cols"],
                    "prev_last_row_num": last_row_num,
                    "curr_first_row_num": lead["first_row_num"],
                    "row_sequence_continuous": row_cont,
                    "first_data_preview": lead["first_data_preview"],
                })
                # Update last row number if continuation carries sequential rows
                if lead["first_row_num"] is not None:
                    lines = _strip_fence_lines(p.get("text", ""))
                    for ln in lines:
                        if ln.startswith("|"):
                            cells = _split_row(ln)
                            if cells:
                                m = re.match(r"^(\d+)\.?$", cells[0].strip())
                                if m:
                                    last_row_num = int(m.group(1))
            else:
                origin = None
                origin_headers = []
                origin_cols = 0
                last_row_num = None

        result.append(p)
        previous = p

    # Preserve same-document cross-reference edges
    refs = build_graph(result)
    for p in result:
        ident = (p["doc"], int(p["page"]))
        for t in sorted(refs.get(ident, set())):
            if t != ident and list(t) not in p["links"]:
                p["links"].append(list(t))

    return result, events


def evaluate_bm25_delta(pages_v4: List[Dict], questions: List[Dict]) -> Dict:
    """Measure CPU-only BM25 Hit@2 & AllEv@2 change from empty-header inheritance."""
    from rank_bm25 import BM25Okapi
    from linkpatram import tokens

    def score_mode(field: str, expand_links: bool) -> Dict:
        corpus = [tokens(p.get(field, p.get("text", ""))) or ["empty"] for p in pages_v4]
        bm25 = BM25Okapi(corpus)
        ids = {(p["doc"], int(p["page"])): i for i, p in enumerate(pages_v4)}
        stats = {"all": [0, 0, 0], "headerless_continuation": [0, 0, 0], "cross_reference": [0, 0, 0]}
        for q in questions:
            gold = {tuple(x) for x in q.get("required_evidence", [])}
            if not gold:
                continue
            sc = bm25.get_scores(tokens(q["question"]))
            order = sorted(range(len(pages_v4)), key=lambda i: (-sc[i], i))
            sel = order[:2]
            if expand_links:
                linked = [ids[tuple(t)] for t in pages_v4[order[0]].get("links", []) if tuple(t) in ids]
                if len(linked) == 1 and linked[0] not in sel:
                    sel = [order[0], linked[0]]
            ret = {(pages_v4[i]["doc"], int(pages_v4[i]["page"])) for i in sel}
            hit = int(bool(gold & ret))
            all_ev = int(gold <= ret)
            for key in ("all", q.get("category")):
                if key in stats:
                    stats[key][0] += 1
                    stats[key][1] += hit
                    stats[key][2] += all_ev
        return {
            k: {
                "n": v[0],
                "hit2": round(v[1] / v[0], 4) if v[0] else None,
                "all_evidence2": round(v[2] / v[0], 4) if v[0] else None,
                "hit_count": v[1],
                "all_ev_count": v[2],
            }
            for k, v in stats.items()
        }

    return {
        "bm25_raw_no_links": score_mode("text", False),
        "bm25_v4_header_only": score_mode("enriched_v4", False),
        "bm25_v4_header_and_links": score_mode("enriched_v4", True),
    }


def main():
    root = Path(__file__).resolve().parent
    src_pages = root / "runs_v2_frozen" / "bharatcrossref_patram" / "pages.json"
    src_qs = root / "results" / "bharatcrossref_v2_questions.json"
    out_dir = root / "results" / "v4_header_eval"
    out_dir.mkdir(parents=True, exist_ok=True)

    pages = json.loads(src_pages.read_text(encoding="utf-8"))
    questions = json.loads(src_qs.read_text(encoding="utf-8"))
    enriched, events = enrich_v4(pages)
    bm25_eval = evaluate_bm25_delta(enriched, questions)

    summary = {
        "source_pages": str(src_pages.relative_to(root)),
        "total_pages": len(pages),
        "v3_inherited_pages": sum(1 for p in pages if p.get("inherited_from")),
        "v4_inherited_pages": len(events),
        "inheritance_events": events,
        "bm25_cpu_ablation": bm25_eval,
    }
    (out_dir / "header_fix_summary.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(summary, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
