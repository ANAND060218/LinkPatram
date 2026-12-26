"""Local document retrieval with explicit reference expansion."""
import argparse, json, re, hashlib, urllib.request
from pathlib import Path

def tokens(s):
    return re.findall(r"\w+",s.lower())
def extract(folder):
    import pymupdf
    out=[]
    for path in sorted(Path(folder).glob("*.pdf")):
        with pymupdf.open(path) as doc:
            for i,page in enumerate(doc):
                out.append(dict(doc=path.name,page=i+1,text=page.get_text(),reader="pymupdf"))
    return out
def _norm_anchor(s):
    s=re.sub(r"[\-\u2010-\u2015]+"," ",s.strip().lower())
    s=re.sub(r"^annex\b","annexure",s)
    return re.sub(r"\s+"," ",s)
def graph(pages):
    atom=r"(?:Annexure|Annex|Appendix|Section|Table|Schedule)\s*[\-\u2010-\u2015]?\s*(?:[IVXLCDM]+|\d+(?:\.\d+)*|[A-Z])"
    hdr_re=re.compile(rf"^\s*(?:[#*_\-\s]*)({atom})\b(?:\s*[:.\-\u2010-\u2015]|\s*$|\s+[A-Z])",re.I)
    ref_re=re.compile(rf"\b(?:see|refer(?:\s+to)?|specified\s+in|given\s+(?:in|at)|details?\s+(?:in|at)|listed\s+in|shown\s+in|as\s+per|vide|in|at)\s+\(?({atom})\b\)?",re.I)
    anchors={}
    for p in pages:
        for line in p["text"].splitlines():
            if len(line.strip())>120:continue
            m=hdr_re.match(line)
            if m:anchors.setdefault((p["doc"],_norm_anchor(m.group(1))),set()).add((p["doc"],p["page"]))
    edges={}
    for p in pages:
        src=(p["doc"],p["page"])
        for a in ref_re.findall(p["text"]):
            targets={t for t in anchors.get((p["doc"],_norm_anchor(a)),set()) if t!=src}
            if len(targets)==1:edges.setdefault(src,set()).update(targets)
    return edges
def search(pages,question,k=3,expand=True):
    from rank_bm25 import BM25Okapi
    if not pages:return []
    scores=BM25Okapi([tokens(p["text"]) or ["empty"] for p in pages]).get_scores(tokens(question))
    ranked=sorted(range(len(pages)),key=lambda i:(-scores[i],i))
    selected=ranked[:k]
    if expand:
        edges=graph(pages)
        ids={(p["doc"],p["page"]):i for i,p in enumerate(pages)}
        for j in ranked[:1]:
            for target in sorted(edges.get((pages[j]["doc"],pages[j]["page"]),set())):
                i=ids[target]
                if i not in selected:selected=selected[:max(0,k-1)]+[i]
    return [pages[i] for i in selected]
def download():
    root=Path("data/pdfs");root.mkdir(parents=True,exist_ok=True)
    manifest=[]
    for name in ["stat1","stat2a"]:
        url=f"https://www.indiabudget.gov.in/doc/eb/{name}.pdf"
        raw=urllib.request.urlopen(url,timeout=90).read()
        if not raw.startswith(b"%PDF"):raise ValueError("Source did not return a PDF")
        (root/f"{name}.pdf").write_bytes(raw)
        manifest.append(dict(file=f"{name}.pdf",source=url,sha256=hashlib.sha256(raw).hexdigest()))
    Path("data/manifest.json").write_text(json.dumps(manifest,indent=2))
def main():
    p=argparse.ArgumentParser()
    p.add_argument("mode",choices=["download","ingest","ask"])
    p.add_argument("--input",default="data/pdfs")
    p.add_argument("--index",default="data/pages.json")
    p.add_argument("--question")
    args=p.parse_args()
    if args.mode=="download":download()
    elif args.mode=="ingest":
        Path(args.index).parent.mkdir(parents=True,exist_ok=True)
        Path(args.index).write_text(json.dumps(extract(args.input),ensure_ascii=False))
    else:
        print(json.dumps(search(json.loads(Path(args.index).read_text(encoding="utf-8")),args.question),ensure_ascii=False,indent=2))
if __name__=="__main__":main()
