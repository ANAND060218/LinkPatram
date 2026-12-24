"""Transformers adapter. Requires verification with gated Patram weights."""
import json, os
class PatramReader:
    def __init__(self):
        import torch
        from transformers import AutoProcessor,AutoModelForImageTextToText
        self.torch=torch
        name="bharatgenai/Patram1.5-7B"
        revision=os.getenv("PATRAM_REVISION","main")
        self.processor=AutoProcessor.from_pretrained(name,token=os.getenv("HF_TOKEN"),revision=revision,trust_remote_code=True)
        dtype=torch.bfloat16 if torch.cuda.get_device_capability()[0]>=8 else torch.float16
        options={"device_map":"auto"}
        if torch.cuda.device_count()>1:
            options["max_memory"]={i:"12GiB" for i in range(torch.cuda.device_count())}
        mode=os.getenv("PATRAM_QUANTIZATION","none")
        if mode in ["4bit","8bit"]:
            from transformers import BitsAndBytesConfig
            options["quantization_config"]=BitsAndBytesConfig(load_in_4bit=mode=="4bit",load_in_8bit=mode=="8bit",bnb_4bit_compute_dtype=dtype)
        self.model=AutoModelForImageTextToText.from_pretrained(name,token=os.getenv("HF_TOKEN"),revision=revision,trust_remote_code=True,torch_dtype=dtype,**options).eval()
    def read(self,images,prompt):
        messages=[{"role":"user","content":[*({"type":"image","image":im} for im in images),{"type":"text","text":prompt}]}]
        inputs=self.processor.apply_chat_template(messages,tokenize=True,add_generation_prompt=True,return_dict=True,return_tensors="pt")
        inputs=inputs.to(self.model.device)
        with self.torch.inference_mode():
            result=self.model.generate(**inputs,max_new_tokens=2048,do_sample=False)
        return self.processor.batch_decode(result[:,inputs["input_ids"].shape[1]:],skip_special_tokens=True)[0]
def ingest(folder,out):
    import pymupdf
    from PIL import Image
    from pathlib import Path
    reader=PatramReader()
    results=[]
    for path in sorted(Path(folder).glob("*.pdf")):
        with pymupdf.open(path) as doc:
            for i,page in enumerate(doc):
                pix=page.get_pixmap(dpi=120)
                im=Image.frombytes("RGB",[pix.width,pix.height],pix.samples)
                text=reader.read([im],"Parse this document to Markdown. Preserve headings, table headers, units and references exactly as visible.")
                results.append(dict(doc=path.name,page=i+1,text=text,reader="patram"))
                Path(out).write_text(json.dumps(results,ensure_ascii=False))
if __name__=="__main__":
    import argparse
    p=argparse.ArgumentParser();p.add_argument("--input",default="data/pdfs");p.add_argument("--output",default="data/patram_pages.json")
    a=p.parse_args();ingest(a.input,a.output)
