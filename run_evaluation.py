"""Run the submission checks and optionally a fresh V4 GPU evaluation."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parent


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--gpu', action='store_true', help='Also rerun V4 with GPU inference')
    parser.add_argument('--full-gpu', action='store_true', help='Rerun V3 datasets/readers and V4 with GPU inference')
    parser.add_argument('--gpu-out', type=Path, help='Output directory for the optional V4 GPU run')
    parser.add_argument('--summary', type=Path, default=ROOT / 'runs_evaluation' / 'summary.json')
    args = parser.parse_args()
    if args.gpu_out and not (args.gpu or args.full_gpu):
        parser.error('--gpu-out requires --gpu')
    env = {**os.environ, 'PYTHONUTF8': '1'}
    timings = {}

    def run(label, command, capture=False):
        print(f'\n=== {label} ===', flush=True)
        start = time.perf_counter()
        result = subprocess.run([sys.executable, *command], cwd=ROOT, env=env,
                                check=True, text=True, encoding='utf-8',
                                stdout=subprocess.PIPE if capture else None)
        timings[label] = round(time.perf_counter() - start, 3)
        return json.loads(result.stdout) if capture else None

    run('Unit tests', ['-m', 'pytest', '-q'])
    v3 = run('V3 archived prediction audit', ['audit_results.py'], True)
    v4 = run('V4 archived prediction audit', ['audit_v4.py'], True)
    summary = {'status': 'PASS', 'scope': 'Archived V3/V4 metrics recomputed from saved predictions; no fresh model inference',
               'v3': v3, 'v4': v4, 'seconds': timings}
    if args.full_gpu:
        # Validate every input before starting expensive model work.
        datasets = [('bharatcrossref_v2', 9, 60), ('mmlong', 2, 19)]
        for name, count, questions in datasets:
            folder = ROOT / 'data' / name
            if not (folder / 'questions.json').is_file() or len(list((folder / 'pdfs').glob('*.pdf'))) != count:
                raise SystemExit(f'Missing or unexpected {name} inputs. Restore the frozen dataset described in REPRODUCE.md.')
            if len(json.loads((folder / 'questions.json').read_text(encoding='utf-8'))) != questions:
                raise SystemExit(f'Unexpected question count for {name}. Restore the frozen dataset.')
        for name, _, _ in datasets:
            folder = ROOT / 'data' / name
            for reader in ('pymupdf', 'tesseract', 'patram'):
                out = ROOT / 'runs_evaluation' / 'fresh_v3' / name / reader
                common = ['--out', str(out)]
                run(f'{name}/{reader} ingest', ['workflow.py', 'ingest', '--reader', reader, '--pdfs', str(folder / 'pdfs'), *common])
                run(f'{name}/{reader} embed', ['workflow.py', 'embed', '--questions', str(folder / 'questions.json'), *common])
                run(f'{name}/{reader} retrieve', ['workflow.py', 'retrieve', '--questions', str(folder / 'questions.json'), *common])
                if reader == 'patram':
                    run(f'{name}/{reader} answer', ['workflow.py', 'answer', '--pdfs', str(folder / 'pdfs'), *common])
        summary['fresh_v3_output'] = str(ROOT / 'runs_evaluation' / 'fresh_v3')
        summary['scope'] += '; V3 pipeline rerun with current prompts, not an exact replay of historical V3'
    if args.gpu or args.full_gpu:
        output = (args.gpu_out or ROOT / 'runs_evaluation' / 'v4_gpu').resolve()
        run('Fresh V4 GPU evaluation', ['run_unseen.py', '--gpu', '--out', str(output)])
        summary['fresh_v4_output'] = str(output)
        summary['scope'] += '; V4 GPU evaluation also run (see fresh_v4_output)'
    target = args.summary.resolve()
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding='utf-8')
    print(f'\nPASS: V3 and V4 audits complete. Summary: {target}')


if __name__ == '__main__':
    try:
        main()
    except subprocess.CalledProcessError as error:
        print(f'Evaluation stopped: command exited {error.returncode}', file=sys.stderr)
        raise SystemExit(error.returncode)
