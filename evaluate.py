"""Retrieval evaluation from supplied, independently labelled questions."""
import argparse,json
from pathlib import Path
from linkpatram import search
def run(pages,questions):
    result={}
    for expand in (False,True):
        records=[]
        for q in questions:
            retrieved=search(pages,q["question"],3,expand)
            got={(r["doc"],r["page"]) for r in retrieved}
            gold={tuple(x) for x in q["required_evidence"]}
            records.append(dict(id=q["id"],answerable=bool(gold),hit=bool(gold&got),complete=bool(gold) and gold<=got,retrieved=sorted(got)))
        valid=[r for r in records if r["answerable"]]
        result["references" if expand else "flat"]=dict(n=len(valid),hit3=sum(r["hit"] for r in valid)/len(valid) if valid else None,complete3=sum(r["complete"] for r in valid)/len(valid) if valid else None,records=records)
    return result
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--index",required=True);p.add_argument("--questions",required=True);p.add_argument("--output",default="results.json")
    a=p.parse_args()
    result=run(json.loads(Path(a.index).read_text()),json.loads(Path(a.questions).read_text()))
    Path(a.output).write_text(json.dumps(result,indent=2))
    print(json.dumps({k:{x:v for x,v in y.items() if x!="records"} for k,y in result.items()},indent=2))
