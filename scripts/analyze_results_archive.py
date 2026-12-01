"""Audit an extracted Hopper results bundle and build research artifacts.
Usage: python scripts/analyze_results_archive.py --input /path/to/extracted --output analysis/final
Requires numpy/matplotlib; never loads models or executes SQL.
"""
import argparse,collections,csv,hashlib,json,random,sys
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from text2sql.core import normalize_sql,summarize,extract_sql
p=argparse.ArgumentParser();p.add_argument('--input',required=True);p.add_argument('--output',required=True);args=p.parse_args()
root=Path(args.input);out=Path(args.output);out.mkdir(parents=True,exist_ok=True)
figdir=out/'figures';figdir.mkdir(exist_ok=True)
def readj(p):return json.loads(p.read_text())
def readl(p):
 rows=[json.loads(s) for s in p.read_text().splitlines() if s.strip()];assert len({r['id'] for r in rows})==len(rows),p
 return {r['id']:r for r in rows}
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def save(name,data): (out/name).write_text(json.dumps(data,indent=2,ensure_ascii=False)+'\n')
def csvsave(name,rows):
 with (out/name).open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
labels={'base':'Pretrained / plain','rank8':'Rank 8 / QV','reference':'Rank 16 / QV','rank32':'Rank 32 / QV','all_linear':'Rank 16 / all projections','fraction25':'25% data / QV','fraction50':'50% data / QV','base_structured':'Pretrained / structured','structured':'Rank 16 / structured'}
order=list(labels);validation=[];audit={'checks':[],'limits':['No SQLite databases, model weights, training/validation JSONL, or environment.txt files were supplied; SQL execution and training were not rerun.','Source and training/validation data hashes are recorded provenance, not independently recomputed from missing source files.']}
manifest=readj(root/'data/processed/manifest.json');data=readl(root/'data/processed/test.jsonl');assert sha(root/'data/processed/test.jsonl')==manifest['splits']['test']['sha256'];assert len(data)==1034 and len({r['db_id'] for r in data.values()})==20
common_valid_ids=None;common_valid_hash=None
for name in order:
 d=root/f'runs/{name}';m=readj(d/'evaluation/metrics.json');scores=readl(d/'evaluation/scores.jsonl');recalc=summarize(list(scores.values()))
 for k in recalc:assert recalc[k]==m[k],(name,k)
 assert all(normalize_sql(r['prediction'])==normalize_sql(r['reference']) if r['exact_match'] else normalize_sql(r['prediction'])!=normalize_sql(r['reference']) for r in scores.values()),name
 if common_valid_ids is None:common_valid_ids=set(scores);common_valid_hash=m['data_sha256']
 assert set(scores)==common_valid_ids and m['data_sha256']==common_valid_hash
 run=readj(d/'run.json') if (d/'run.json').exists() else None
 row=dict(run=name,label=labels[name],n=m['n'],exact_match_percent=100*m['exact_match'],execution_percent=100*m['execution_accuracy'],correct=sum(r['execution_match'] is True for r in scores.values()),trainable_parameters=run['trainable_parameters'] if run else 0,train_kept=run['token_counts']['train']['kept'] if run else 0,train_seconds=run['seconds'] if run else '',peak_allocated_gib=run['peak_gpu_allocated_bytes']/1024**3 if run else '')
 if run:
  assert run['config']==readj(root/f'configs/{name}.json')
  assert run['data_hashes']['validation']==common_valid_hash
  h=readj(d/'history.json');es=[x for x in h if 'eval_loss'in x];assert len(es)==3
  best=min(es,key=lambda x:x['eval_loss']);row.update(best_epoch=best['epoch'],best_eval_loss=best['eval_loss'],final_eval_loss=es[-1]['eval_loss'],optimizer_steps=es[-1]['step'])
 else:row.update(best_epoch='',best_eval_loss='',final_eval_loss='',optimizer_steps='')
 validation.append(row)
assert common_valid_hash==manifest['splits']['validation']['sha256'];csvsave('validation_results.csv',validation)
audit['checks'].append('All nine validation summaries exactly reproduce from saved per-question scores; normalized exact match independently recomputed; shared IDs/hash verified.')
runs={};original={}
for name in ['base','selected']:
 d=root/f'final_runs/{name}';rows=readl(d/'evaluation/scores.jsonl');pred=readl(d/'predictions.jsonl');m=readj(d/'evaluation/metrics.json')
 assert set(rows)==set(data)==set(pred)
 assert m['data_sha256']==sha(root/'data/processed/test.jsonl') and m['prediction_sha256']==sha(d/'predictions.jsonl')
 for k,v in summarize(list(rows.values())).items():assert m[k]==v
 for k,r in rows.items():
  assert r['reference']==data[k]['sql'] and r['question']==data[k]['question'] and r['db_id']==data[k]['db_id']
  assert r['prediction']==extract_sql(pred[k]['prediction'])
  assert r['exact_match']==(normalize_sql(r['prediction'])==normalize_sql(r['reference']))
 runs[name]=rows;original[name]=m
excluded=sorted(k for k in data if any(r[k]['execution_match'] is None for r in runs.values()));ids=sorted(set(data)-set(excluded));assert len(ids)==1031
assert readj(root/'final_runs/selected-config.json')==readj(root/'configs/all_linear.json')
for name in ['base','selected']:
 meta=readj(root/f'final_runs/{name}/predictions.jsonl.meta.json');assert meta['config']==readj(root/f'final_runs/{name}-config.json')
audit['checks'].append('Held-out data/prediction hashes, 1,034 unique IDs, references, extracted predictions, exact-match flags, original metric summaries, and selected config verified.')
trans=collections.Counter();perdb=collections.defaultdict(lambda:dict(n=0,base_correct=0,selected_correct=0));paired=[]
for k in ids:
 b,s=runs['base'][k],runs['selected'][k];assert isinstance(b['execution_match'],bool) and isinstance(s['execution_match'],bool)
 outcome='both_correct' if b['execution_match'] and s['execution_match'] else 'corrected' if s['execution_match'] else 'regressed' if b['execution_match'] else 'both_wrong';trans[outcome]+=1
 db=perdb[b['db_id']];db['n']+=1;db['base_correct']+=b['execution_match'];db['selected_correct']+=s['execution_match']
 paired.append(dict(id=k,db_id=b['db_id'],outcome=outcome,base_correct=b['execution_match'],selected_correct=s['execution_match']))
summary=dict(protocol='Union of reference failures excluded from both execution scores',excluded_ids=excluded,execution_n=len(ids),test_n=len(data),paired_outcomes=dict(trans),models={})
for name,rows in runs.items():
 summary['models'][name]=dict(correct=sum(rows[k]['execution_match'] for k in ids),execution_accuracy=sum(rows[k]['execution_match'] for k in ids)/len(ids),exact_match=sum(r['exact_match'] for r in rows.values())/len(data),errors=dict(collections.Counter(rows[k]['category'] for k in ids if rows[k]['execution_match'] is False)))
summary['gain_percentage_points']=100*(summary['models']['selected']['execution_accuracy']-summary['models']['base']['execution_accuracy'])
recorded=readj(root/'final_runs/common_execution_comparison.json');assert summary['excluded_ids']==recorded['excluded_ids'];assert summary['execution_n']==recorded['execution_n']
for n in runs:assert summary['models'][n]['execution_accuracy']==recorded['models'][n]['execution_accuracy']
dbs=sorted(perdb);array=np.array([[perdb[x]['n'],perdb[x]['base_correct'],perdb[x]['selected_correct']] for x in dbs]);rng=np.random.default_rng(42);samples=array[rng.integers(0,len(dbs),size=(10000,len(dbs)))].sum(axis=1);boot=100*(samples[:,2]-samples[:,1])/samples[:,0];ci=np.quantile(boot,[.025,.975])
summary['paired_database_cluster_bootstrap']=dict(replicates=10000,seed=42,databases=len(dbs),gain_pp_ci95=list(ci),interpretation='Percentile interval from resampling database clusters with replacement, retaining question-weighted accuracy. Sampling uncertainty conditional on these fixed model runs; not training-seed or evaluator-timeout uncertainty.')
summary['reference_failures']=[dict(id=k,db_id=data[k]['db_id'],base_error=runs['base'][k].get('error'),selected_error=runs['selected'][k].get('error')) for k in excluded]
save('heldout_summary.json',summary);save('verification.json',audit);csvsave('paired_outcomes.csv',paired)
dbrows=[dict(db_id=db,**perdb[db],base_percent=100*perdb[db]['base_correct']/perdb[db]['n'],selected_percent=100*perdb[db]['selected_correct']/perdb[db]['n'],gain_pp=100*(perdb[db]['selected_correct']-perdb[db]['base_correct'])/perdb[db]['n']) for db in dbs];csvsave('per_database.csv',dbrows)
# Fixed simple-random sample from selected executable semantic mismatches. Labels intentionally blank.
semantic=sorted(k for k in ids if runs['selected'][k]['category']=='semantic_review');sample=random.Random(42).sample(semantic,40)
review=[]
for k in sample:
 r=runs['selected'][k];review.append(dict(id=k,db_id=r['db_id'],question=r['question'],schema=data[k]['schema'],reference=r['reference'],prediction=r['prediction'],primary_category='',secondary_categories='',notes='',reviewer='',review_status='pending'))
csvsave('semantic_review_sample_40.csv',review)
save('review_sampling.json',dict(population='Selected-model semantic_review cases on common execution subset',population_n=len(semantic),sample_n=40,seed=42,algorithm='Python random.Random(42).sample over lexicographically sorted IDs',ids=sample,categories=['join','filter_or_value','aggregation_or_grouping','projection','ordering_or_limit','set_logic_or_nested_query','ambiguous_or_reference_issue','other'],note='No labels are inferred automatically; sample is not representative of all failures or all queries.'))
# Real records for demo import: full common subset plus balanced small showcase.
def record(k):
 b,s=runs['base'][k],runs['selected'][k]
 return dict(id=k,db_id=data[k]['db_id'],question=data[k]['question'],schema=data[k]['schema'],reference=data[k]['sql'],baseline=b['prediction'],finetuned=s['prediction'],baseline_execution_match=b['execution_match'],finetuned_execution_match=s['execution_match'])
save('demo-comparison-all.json',[record(k) for k in ids])
show=[]
for outcome,n in [('corrected',4),('regressed',3),('both_wrong',3),('both_correct',2)]:
 candidates=sorted([x['id'] for x in paired if x['outcome']==outcome],key=lambda k:(len(data[k]['schema'])+len(runs['selected'][k]['prediction'])+len(runs['base'][k]['prediction']),k))
 used=set()
 for k in candidates:
  if data[k]['db_id'] in used:continue
  show.append(k);used.add(data[k]['db_id'])
  if len(used)>=n:break
save('demo-comparison-showcase.json',[record(k) for k in show]);save('demo-selection.json',dict(ids=show,rule='Short-schema examples, distinct database within each outcome: 4 corrections, 3 regressions, 3 persistent failures, 2 shared successes. Curated for explanation, not an unbiased error sample.'))
# Paper-friendly figures, all as PNG and PDF.
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.spines.top':False,'axes.spines.right':False,'axes.titleweight':'bold','savefig.bbox':'tight'})
green='#197558';gray='#71847c';purple='#7762a7'
def finish(fig,name):
 fig.tight_layout();fig.savefig(figdir/(name+'.png'),dpi=200);fig.savefig(figdir/(name+'.pdf'));plt.close(fig)
fig,ax=plt.subplots(figsize=(9,5));y=np.arange(len(validation));ax.barh(y-.17,[r['execution_percent'] for r in validation],height=.32,label='Execution',color=green);ax.barh(y+.17,[r['exact_match_percent'] for r in validation],height=.32,label='Normalized exact match',color='#a9cbb8');ax.set(yticks=y,yticklabels=[r['label'] for r in validation],xlim=(0,100),xlabel='Validation accuracy (%)',title='Controlled comparisons on 834 validation questions');ax.invert_yaxis();ax.legend(loc='lower right');finish(fig,'validation_comparison')
fig,axes=plt.subplots(1,2,figsize=(9,3.5));x=np.arange(2)
for ax,key,title_,den in [(axes[0],'execution_accuracy','Execution accuracy',1031),(axes[1],'exact_match','Normalized exact match',1034)]:
 values=[100*summary['models'][n][key] for n in ['base','selected']];ax.bar(x,values,color=[gray,green],width=.55);ax.set(xticks=x,xticklabels=['Pretrained','Selected QLoRA'],ylim=(0,100),ylabel='Accuracy (%)',title=f'{title_} (n={den})')
 for i,v in enumerate(values):ax.text(i,v+2,f'{v:.2f}%',ha='center')
finish(fig,'heldout_comparison')
fig,ax=plt.subplots(figsize=(7,4))
for name,color in [('reference',gray),('all_linear',green),('rank8','#3e78aa'),('rank32',purple),('structured','#b68848')]:
 h=readj(root/f'runs/{name}/history.json');e=[r for r in h if 'eval_loss'in r];ax.plot([r['epoch'] for r in e],[r['eval_loss'] for r in e],marker='o',label=labels[name],color=color)
ax.set(xlabel='Epoch',ylabel='Validation token loss',xticks=[1,2,3],title='Best observed validation loss occurs at epoch 1');ax.legend(fontsize=8);finish(fig,'validation_learning_curves')
fig,ax=plt.subplots(figsize=(7,4))
for name,color in [('reference',gray),('all_linear',green),('rank8','#3e78aa'),('rank32',purple)]:
 h=readj(root/f'runs/{name}/history.json');e=[r for r in h if 'loss'in r];ax.plot([r['epoch'] for r in e],[r['loss'] for r in e],label=labels[name],color=color,alpha=.9)
ax.set(xlabel='Epoch',ylabel='Logged training token loss',title='Training loss continues falling');ax.legend(fontsize=8);finish(fig,'training_learning_curves')
fig,ax=plt.subplots(figsize=(6.5,3.8));ns=['fraction25','fraction50','reference'];rs=[next(r for r in validation if r['run']==n) for n in ns];ax.plot([25,50,100],[r['execution_percent'] for r in rs],marker='o',color=green);ax.set(xlabel='Selected training-data fraction (%)',ylabel='Execution accuracy (%)',ylim=(0,100),xticks=[25,50,100],title='Data size and update budget increase together')
for x,r in zip([25,50,100],rs):ax.annotate(f"{r['execution_percent']:.2f}%",(x,r['execution_percent']),xytext=(0,10),textcoords='offset points',ha='center')
finish(fig,'training_size')
fig,ax=plt.subplots(figsize=(8,5));dbrows_sorted=sorted(dbrows,key=lambda r:r['gain_pp']);ax.barh([r['db_id'] for r in dbrows_sorted],[r['gain_pp'] for r in dbrows_sorted],color=[green if r['gain_pp']>=0 else '#b25b52' for r in dbrows_sorted]);ax.axvline(0,color=gray,lw=1);ax.set(xlabel='Selected minus baseline execution accuracy (percentage points)',title='Held-out gains vary across databases');finish(fig,'per_database_gain')
fig,ax=plt.subplots(figsize=(7,3.7));names=['both_correct','corrected','regressed','both_wrong'];vals=[trans[n] for n in names];ax.bar(['Both correct','Corrected','Regressed','Both wrong'],vals,color=[gray,green,'#b25b52','#b5bdba']);ax.set(ylabel='Questions',title='Paired outcomes on 1,031 shared questions');
for i,v in enumerate(vals):ax.text(i,v+5,str(v),ha='center')
ax.set_ylim(0,max(vals)*1.15);finish(fig,'paired_outcomes')
print(json.dumps(summary,indent=2));print('Verified validation runs:',len(validation));print('Artifacts:',out)
