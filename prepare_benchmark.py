"""Download full public benchmark documents and a deterministic small subset."""
import argparse,ast,hashlib,json,urllib.request
from pathlib import Path
from urllib.parse import quote
import pandas as pd
REPO="https://huggingface.co/datasets/yubo2333/MMLongBench-Doc"
def get(url,path):
    path.parent.mkdir(parents=True,exist_ok=True)
    if not path.exists():urllib.request.urlretrieve(url,path)
def prepare(root,count,base):
    root=Path(root); get(REPO+"/resolve/main/data/train-00000-of-00001.parquet",root/"labels.parquet")
    df=pd.read_parquet(root/"labels.parquet")
    # Deterministic corpus selection, never choose pages using answer labels.
    docs=sorted(df.doc_id.unique())[:count]
    rows=[];manifest=[]
    for name in docs:
        target=root/"pdfs"/Path(name).name
        if target.name!=name:raise ValueError("Unexpected document path")
        get(REPO+"/resolve/main/documents/"+quote(name),target)
        if not target.read_bytes().startswith(b"%PDF"):raise ValueError("Invalid PDF")
        manifest.append({"doc":name,"sha256":hashlib.sha256(target.read_bytes()).hexdigest(),"source":REPO+"/resolve/main/documents/"+quote(name)})
    for index,r in df[df.doc_id.isin(docs)].iterrows():
        raw=ast.literal_eval(r.evidence_pages)
        evidence=[[r.doc_id,int(x)+1-base] for x in raw if int(x)>=base]
        rows.append({"id":f"MML-{index}","family_id":f"MML-{index}","question":r.question,"answer":r.answer,"required_evidence":evidence,"sources":r.evidence_sources,"language":"en"})
    (root/"questions.json").write_text(json.dumps(rows,indent=2,ensure_ascii=False))
    (root/"manifest.json").write_text(json.dumps({"source":REPO,"selection":"first N sorted document IDs; complete documents; every associated question","evidence_page_base":base,"documents":manifest},indent=2))
    print(len(docs),"complete documents",len(rows),"questions")
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--out",default="data/mmlong");p.add_argument("--documents",type=int,default=2);p.add_argument("--evidence-page-base",type=int,choices=[0,1],default=1)
    a=p.parse_args();prepare(a.out,a.documents,a.evidence_page_base)
