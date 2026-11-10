import csv
import json
from pathlib import Path

def analyze(runs, output):
    import os
    os.environ.setdefault('MPLCONFIGDIR', str(Path(output)/'.mplcache'))
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    output=Path(output); output.mkdir(parents=True,exist_ok=True)
    rows=[]
    for path in sorted(Path(runs).glob('*/evaluation/metrics.json')):
        m=json.loads(path.read_text()); rows.append({'run':path.parent.parent.name,**{k:m.get(k) for k in ['n','exact_match','execution_n','execution_accuracy','data_sha256']}})
    if not rows: raise ValueError('No */evaluation/metrics.json found')
    if len({r['data_sha256'] for r in rows}) != 1: raise ValueError('Cannot compare different evaluation datasets')
    with (output/'results.csv').open('w') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    fig,ax=plt.subplots(figsize=(max(7,len(rows)*.8),4))
    ax.bar([r['run'] for r in rows],[r['exact_match'] for r in rows]); ax.set(ylabel='Normalized exact match',ylim=(0,1))
    ax.tick_params(axis='x',labelrotation=65); fig.tight_layout(); fig.savefig(output/'exact_match.png',dpi=180); plt.close(fig)
    for path in Path(runs).glob('*/history.json'):
        history=json.loads(path.read_text()); fig,ax=plt.subplots()
        for key in ['loss','eval_loss']:
            points=[r for r in history if key in r]; ax.plot([r['epoch'] for r in points],[r[key] for r in points],label=key)
        ax.set(xlabel='Epoch',ylabel='Loss'); ax.legend(); fig.tight_layout(); fig.savefig(output/(path.parent.name+'_learning.png'),dpi=180); plt.close(fig)
