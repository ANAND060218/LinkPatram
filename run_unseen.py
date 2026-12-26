"""One-command isolated evaluation. Each GPU stage releases its model on exit."""
import argparse
import hashlib
import json
import os
import platform
import subprocess
import sys
import time
from pathlib import Path
from prepare_unseen import prepare

ROOT=Path(__file__).resolve().parent


def run(gpu=False,output=None):
    data=ROOT/'data/unseen_v4'
    prepare(data)
    output=output or ROOT/'runs_v4'/('unseen_gpu' if gpu else 'unseen_cpu')
    output.mkdir(parents=True,exist_ok=True)
    questions=data/'questions.json'
    digest=hashlib.sha256(questions.read_bytes()).hexdigest()
    try:commit=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()
    except subprocess.CalledProcessError:commit='unavailable'
    provenance=dict(question_sha256=digest,code_commit=commit,python=platform.python_version(),
                    patram_revision=os.getenv('PATRAM_REVISION','main'),
                    embedding_revision=os.getenv('EMBEDDING_REVISION','main'),gpu=gpu,
                    data_manifest=json.loads((data/'manifest.json').read_text(encoding='utf-8')))
    manifest=output/'provenance.json'
    if manifest.exists() and json.loads(manifest.read_text(encoding='utf-8'))!=provenance:
        raise ValueError('Provenance changed: use a new --out directory to preserve earlier results')
    manifest.write_text(json.dumps(provenance,indent=2),encoding='utf-8')
    timers={}
    def stage(args):
        start=time.perf_counter()
        subprocess.run([sys.executable,'-u','workflow.py',*map(str,args)],cwd=ROOT,check=True,
                       env={**os.environ,'PYTHONUTF8':'1'})
        timers[' '.join(map(str,args))]=round(time.perf_counter()-start,3)
        (output/'timings.json').write_text(json.dumps(timers,indent=2),encoding='utf-8')
    conditions=[('digital_pymupdf','pymupdf',data/'pdfs'),('raster_pymupdf','pymupdf',data/'rasterized')]
    if gpu:conditions += [('raster_tesseract','tesseract',data/'rasterized'),('raster_patram','patram',data/'rasterized')]
    summary={}
    for name,reader,pdfs in conditions:
        out=output/name
        stage(['ingest','--reader',reader,'--pdfs',pdfs,'--out',out])
        if gpu:stage(['embed','--out',out,'--questions',questions])
        stage(['retrieve','--out',out,'--questions',questions])
        if gpu and reader=='patram':stage(['answer','--out',out,'--pdfs',pdfs])
        summary[name]=json.loads((out/'metrics.json').read_text(encoding='utf-8'))
        (output/'summary.json').write_text(json.dumps(summary,indent=2),encoding='utf-8')
    print(json.dumps({'status':'COMPLETE','gpu_inference':gpu,'output':str(output),'conditions':list(summary)},indent=2))


if __name__=='__main__':
    parser=argparse.ArgumentParser();mode=parser.add_mutually_exclusive_group(required=True)
    mode.add_argument('--gpu',action='store_true');mode.add_argument('--cpu',action='store_true')
    parser.add_argument('--out',type=Path)
    args=parser.parse_args();run(args.gpu,args.out)
