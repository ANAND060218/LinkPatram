"""Download checksum-pinned public PDFs and make a labelled raster stress condition."""
import argparse
import hashlib
import json
import urllib.request
from pathlib import Path
import pymupdf

ROOT=Path(__file__).resolve().parent
SOURCES=[
    dict(file='aditya_l1.pdf',url='https://www.isro.gov.in/media_isro/pdf/AdityaL1_Mission_Brochure.pdf',
         sha256='5966f7628807bb088cce637621ef1b4294b3f1a650df31efd1ce45f0236d663a',pages=8),
    dict(file='chandrayaan3.pdf',url='https://www.sac.gov.in/SAC_Industry_Portal/images/prg/Chandrayaan-3.pdf',
         sha256='beb2594932a966f3cee6f4e73f8a6c4d547185a331323341ec9de62a1d7c7854',pages=12),
]


def prepare(destination):
    original=destination/'pdfs'; raster=destination/'rasterized'
    original.mkdir(parents=True,exist_ok=True);raster.mkdir(parents=True,exist_ok=True)
    manifest=[]
    for source in SOURCES:
        path=original/source['file']
        if not path.exists():
            req=urllib.request.Request(source['url'],headers={'User-Agent':'LinkPatram research evaluation'})
            with urllib.request.urlopen(req,timeout=120) as response:
                raw=response.read()
            if not raw.startswith(b'%PDF'):raise ValueError('Source is not a PDF')
            path.write_bytes(raw)
        digest=hashlib.sha256(path.read_bytes()).hexdigest()
        if digest!=source['sha256']:raise ValueError(f"Source changed: {source['file']}; re-review labels before running")
        target=raster/source['file']
        with pymupdf.open(path) as doc:
            assert doc.page_count==source['pages']
            chars=[len(p.get_text().strip()) for p in doc]
            if not target.exists():
                output=pymupdf.open()
                for page in doc:
                    pix=page.get_pixmap(dpi=120,colorspace=pymupdf.csRGB)
                    output.new_page(width=page.rect.width,height=page.rect.height).insert_image(page.rect,stream=pix.tobytes('png'))
                output.save(target,deflate=True);output.close()
        with pymupdf.open(target) as doc:
            assert len(doc)==source['pages']
            assert all(not p.get_text().strip() for p in doc), 'Raster condition contains a text layer'
        manifest.append({**source,'original_text_chars':sum(chars),
                         'raster_sha256':hashlib.sha256(target.read_bytes()).hexdigest(),
                         'condition':'120 dpi rasterization of born-digital original; NOT an archival scan'})
    questions=json.loads((ROOT/'benchmarks/unseen_v4/questions.json').read_text(encoding='utf-8'))
    old=json.loads((ROOT/'results/bharatcrossref_v2_questions.json').read_text(encoding='utf-8'))
    old_docs={p[0] for q in old for p in q['required_evidence']}
    assert not old_docs & {s['file'] for s in SOURCES}
    for q in questions:
        for doc,page in q['required_evidence']:
            assert any(s['file']==doc and 1<=page<=s['pages'] for s in SOURCES)
    (destination/'questions.json').write_text(json.dumps(questions,ensure_ascii=False,indent=2),encoding='utf-8')
    (destination/'manifest.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8')
    print(json.dumps({'documents':len(SOURCES),'pages':sum(s['pages'] for s in SOURCES),
                      'questions':len(questions),'manifest':str(destination/'manifest.json')},indent=2))


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--out',type=Path,default=ROOT/'data/unseen_v4')
    prepare(parser.parse_args().out)
