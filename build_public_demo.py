"""Build a portable, read-only evidence demo from recorded project results."""
import base64
import json
from pathlib import Path
import pymupdf

ROOT=Path(__file__).resolve().parent
CASES=['BCR-XR-07-en','BCR-XR-04-ta','BCR-XR-01-ta','BCR-UA-01-en']
SYSTEMS=['hybrid_flat','hybrid_structural','adaptive']


def read(path):return json.loads(path.read_text(encoding='utf-8'))


def build():
    questions={q['id']:q for q in read(ROOT/'results/bharatcrossref_v2_questions.json')}
    answers=read(ROOT/'results/v3/bharatcrossref_patram/answers.json')
    pages={};cases=[]
    for qid in CASES:
        rows={r['system']:r for r in answers if r['id']==qid and r['system'] in SYSTEMS}
        case={'id':qid,'question':questions[qid]['question'],'language':questions[qid]['language'],'systems':{}}
        for system,row in rows.items():
            ids=[]
            for doc,page in row['retrieved']:
                key=f'{doc}:{page}'
                if key not in pages:
                    path=ROOT/'data/bharatcrossref_v2/pdfs'/doc
                    if path.name!=doc:raise ValueError('Invalid document name')
                    with pymupdf.open(path) as pdf:
                        pix=pdf[page-1].get_pixmap(dpi=90,colorspace=pymupdf.csRGB)
                        pages[key]='data:image/jpeg;base64,'+base64.b64encode(pix.tobytes('jpeg',jpg_quality=78)).decode()
                ids.append(key)
            case['systems'][system]={k:row.get(k) for k in ['answer','status','citations']}
            case['systems'][system]['pages']=ids
        cases.append(case)
    payload=json.dumps({'cases':cases,'images':pages},ensure_ascii=False).replace('<','\\u003c')
    template=(ROOT/'report/public_demo_template.html').read_text(encoding='utf-8')
    out=ROOT/'docs';out.mkdir(exist_ok=True)
    (out/'index.html').write_text(template.replace('/*DATA*/',payload),encoding='utf-8')
    print(f'Built {len(cases)} cases and {len(pages)} source pages in docs/index.html')


if __name__=='__main__':build()
