"""Read-only audit of frozen V3 predictions. Exit nonzero on a mismatch."""
import hashlib
import json
from pathlib import Path
from answer_contract import validate_answer
from workflow import decode

ROOT = Path(__file__).resolve().parent


def norm(s):
    return " ".join(str(s).casefold().split())


def metrics(rows):
    answerable = [r for r in rows if r['gold']]
    n = len(answerable)
    hit = sum(bool(set(map(tuple,r['gold'])) & set(map(tuple,r['retrieved']))) for r in answerable)
    complete = sum(set(map(tuple,r['gold'])) <= set(map(tuple,r['retrieved'])) for r in answerable)
    exact = sum(r.get('status') == 'SUPPORTED' and norm(r.get('answer','')) == norm(r['gold_answer']) for r in answerable)
    tp = sum(not r['gold'] and r.get('status') == 'NOT_FOUND' for r in rows)
    fp = sum(bool(r['gold']) and r.get('status') == 'NOT_FOUND' for r in rows)
    fn = sum(not r['gold'] and r.get('status') != 'NOT_FOUND' for r in rows)
    return dict(queries=len(rows),answerable=n,hit_count=hit,complete_count=complete,exact_count=exact,
                hit2=hit/n if n else None,all_evidence2=complete/n if n else None,
                exact_match=exact/n if n else None,errors=sum(r.get('status')=='ERROR' for r in rows),
                abstention_f1=2*tp/(2*tp+fp+fn) if 2*tp+fp+fn else None)


def audit(root=ROOT):
    report = {'scope':'Frozen V3 artifacts; no inference rerun', 'datasets':{}, 'mismatches':[]}
    for dataset, expected_queries in [('bharatcrossref_patram',60),('mmlong_patram',19)]:
        folder=root/'results'/'v3'/dataset
        raw=(folder/'answers.json').read_bytes()
        rows=json.loads(raw)
        frozen=json.loads((folder/'metrics.json').read_text(encoding='utf-8'))
        keys=[(r['system'],r['id']) for r in rows]
        if len(keys)!=len(set(keys)):
            report['mismatches'].append(f'{dataset}: duplicate prediction IDs')
        for r in rows:
            try:
                value=decode(r['raw'])
                # Frozen V3 stored str(answer), including numeric/list JSON answers.
                # Reproduce that historical serialization; do not rewrite or rescore it.
                value['answer']=str(value.get('answer',''))
                mapped=validate_answer(value,r['retrieved'])
                if mapped['citations']!=r['citations'] or mapped['status']!=r['status']:
                    raise ValueError('Stored citation/status differs from raw response')
                if r['status']=='SUPPORTED' and mapped['answer']!=r['answer']:
                    raise ValueError('Stored answer differs from raw response')
            except (ValueError,KeyError) as error:
                report['mismatches'].append(f"{dataset}/{r['system']}/{r['id']}: {error}")
        systems={}
        for system, recorded in frozen.items():
            selected=[r for r in rows if r['system']==system]
            actual=metrics(selected)
            if len(selected)!=expected_queries:
                report['mismatches'].append(f'{dataset}/{system}: incomplete result set')
            for key in ['queries','answerable','hit2','all_evidence2','exact_match','errors','abstention_f1']:
                if recorded.get(key) is None and actual[key] is None:
                    continue
                if recorded.get(key) is None or actual[key] is None or abs(recorded[key]-actual[key])>0.000051:
                    report['mismatches'].append(f'{dataset}/{system}/{key}: {recorded.get(key)} != {actual[key]}')
            systems[system]=actual
        report['datasets'][dataset]={'rows':len(rows),'sha256':hashlib.sha256(raw).hexdigest(),'metrics':systems}
    return report


if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser()
    parser.add_argument('--output',type=Path)
    args=parser.parse_args()
    report=audit()
    text=json.dumps(report,indent=2,ensure_ascii=False)
    print(text)
    if args.output:
        args.output.parent.mkdir(parents=True,exist_ok=True)
        args.output.write_text(text,encoding='utf-8')
    raise SystemExit(bool(report['mismatches']))
