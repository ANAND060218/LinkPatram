"""Structure enrichment, embedding retrieval and provenance."""
import json,re,hashlib
from pathlib import Path
import numpy as np
from rank_bm25 import BM25Okapi
from linkpatram import graph,tokens

INDIC_RANGES = ((0x0900,0x097F),(0x0980,0x09FF),(0x0A00,0x0A7F),
                (0x0A80,0x0AFF),(0x0B00,0x0B7F),(0x0B80,0x0BFF),
                (0x0C00,0x0C7F),(0x0C80,0x0CFF),(0x0D00,0x0D7F),
                (0x0D80,0x0DFF),(0x0600,0x06FF))

def fusion_weight(question):
    """Choose a retrieval weight from script alone, without claiming accuracy."""
    if any(start <= ord(ch) <= end for ch in question for start,end in INDIC_RANGES):
        return .2
    return .75 if re.search(r'\d',question) else .5
def identity(p):return (p["doc"],int(p["page"]))
def enrich(pages):
    result=[]; previous=None; origin=None
    for source in sorted(pages,key=identity):
        p=dict(source);p["links"]=[];p["enriched"]=p["text"]
        headers=p.get("headers",[])
        if headers:origin=p
        elif (previous and origin and identity(previous)==(p["doc"],p["page"]-1)
              and p.get("continued") is True and p.get("columns",0)>0
              and p["columns"]==origin.get("columns")
              and p.get("section") and p.get("section")==origin.get("section")
              and p.get("unit")==origin.get("unit")
              and not p.get("new_table",False)):
            p["enriched"]="Inherited headers from page "+str(origin["page"])+": "+json.dumps(origin["headers"],ensure_ascii=False)+"\n"+p["text"]
            p["links"].append(list(identity(origin)))
        else:origin=None
        result.append(p);previous=p
    refs=graph(result)
    for p in result:p["links"]+= [list(x) for x in sorted(refs.get(identity(p),set())) if x!=identity(p)]
    return result
def normal(a):
    a=np.asarray(a,dtype=np.float32)
    return a/np.maximum(np.linalg.norm(a,axis=-1,keepdims=True),1e-12)
class Encoder:
    def __init__(self,name="bharatgenai/Param2-Embedding-1.4B"):
        import torch
        self.name=name;self.torch=torch
        import os
        revision=os.getenv("EMBEDDING_REVISION","main")
        if name=="BAAI/bge-m3":
            from sentence_transformers import SentenceTransformer
            self.model=SentenceTransformer(name)
        else:
            from transformers import AutoModel,AutoTokenizer
            self.tok=AutoTokenizer.from_pretrained(name,revision=revision,trust_remote_code=True)
            device="cuda" if torch.cuda.is_available() else "cpu"
            dtype=torch.float16 if device=="cuda" else torch.float32
            self.model=AutoModel.from_pretrained(name,revision=revision,trust_remote_code=True,torch_dtype=dtype).to(device).eval()
    def encode(self,texts,query=False):
        if self.name=="BAAI/bge-m3":return normal(self.model.encode(texts,batch_size=2,normalize_embeddings=True))
        arrays=[]
        for start in range(0,len(texts),2):
            with self.torch.inference_mode():
                v=self.model.encode(texts[start:start+2],self.tok,instruction="Retrieve text based on user query." if query else "",max_length=2048)
            arrays.append(v.detach().float().cpu().numpy())
        return normal(np.concatenate(arrays))
def chunks(pages,field):
    result=[]
    for i,p in enumerate(pages):
        text=p[field]
        for start in range(0,max(1,len(text)),2400):
            result.append((i,text[start:start+3000]))
    return result
def rank(pages,q,k=3,structured=True,vectors=None,qvector=None,dimensions=None,adaptive=False):
    field="enriched" if structured else "text"
    lexical=BM25Okapi([tokens(p[field]) or ["empty"] for p in pages]).get_scores(tokens(q))
    ranks=[sorted(range(len(pages)),key=lambda i:(-lexical[i],i))]
    weight=.5
    if adaptive:
        weight=fusion_weight(q)
    weights=[weight]
    if vectors is not None:
        matrix,owners=vectors
        dim=dimensions or matrix.shape[1]
        scores=normal(matrix[:,:dim])@normal(qvector[:dim])
        page_scores=np.full(len(pages),-np.inf)
        for owner,score in zip(owners,scores):page_scores[int(owner)]=max(page_scores[int(owner)],score)
        ranks.append(sorted(range(len(pages)),key=lambda i:(-page_scores[i],i)));weights.append(1-weight)
    combined={}
    for order,w in zip(ranks,weights):
        for pos,i in enumerate(order,1):combined[i]=combined.get(i,0)+w/(60+pos)
    order=sorted(combined,key=lambda i:(-combined[i],i))
    selected=order[:k]
    if structured:
        ids={identity(p):i for i,p in enumerate(pages)}
        linked=[ids[tuple(t)] for t in pages[order[0]].get("links",[]) if tuple(t) in ids]
        if len(linked)==1 and linked[0] not in selected and k>=2:selected=selected[:k-1]+linked
    return [pages[i] for i in selected]
def save(path,obj):
    p=Path(path);p.parent.mkdir(parents=True,exist_ok=True)
    t=p.with_suffix(p.suffix+".tmp");t.write_text(json.dumps(obj,ensure_ascii=False,indent=2),encoding="utf-8");t.replace(p)
