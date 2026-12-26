"""Check the archived V4 predictions and metrics without modifying them."""
import json
from pathlib import Path
from answer_contract import validate_answer
from audit_results import metrics
from workflow import decode

ROOT=Path(__file__).resolve().parent


def audit():
    base=ROOT/'results/v4_unseen_gpu'
    rows=json.loads((base/'raster_patram/answers.json').read_text(encoding='utf-8'))
    recorded=json.loads((base/'raster_patram/metrics.json').read_text(encoding='utf-8'))
    questions=json.loads((ROOT/'benchmarks/unseen_v4/questions.json').read_text(encoding='utf-8'))
    labels={q['id']:q for q in questions}
    errors=[];seen=set();systems={}
    for row in rows:
        key=(row['system'],row['id'])
        if key in seen:errors.append(f'duplicate {key}')
        seen.add(key)
        try:
            q=labels[row['id']]
            if row['gold']!=q['required_evidence'] or row['gold_answer']!=q['answer']:
                raise ValueError('label mismatch')
            value=validate_answer(decode(row['raw']),row['retrieved'])
            if any(value[k]!=row[k] for k in ('status','answer','citations')):
                raise ValueError('raw response mismatch')
        except (KeyError,ValueError) as exc:errors.append(f'{key}: {exc}')
    for name,expected in recorded.items():
        subset=[r for r in rows if r['system']==name]
        result=metrics(subset);systems[name]=result
        if len(subset)!=len(labels):errors.append(f'{name}: incomplete')
        for k in ('hit2','all_evidence2','exact_match','abstention_f1','errors'):
            if expected.get(k) is None or result[k] is None or abs(expected[k]-result[k])>1e-8:
                errors.append(f'{name}/{k}: mismatch')
    return dict(rows=len(rows),systems=systems,mismatches=errors)


if __name__=='__main__':
    result=audit()
    print(json.dumps(result,indent=2))
    raise SystemExit(bool(result['mismatches']))
