"""Post-hoc SQL-structure analysis of saved held-out scores; no model/SQL rerun.
Dependency: sqlglot==28.0.0. Example: python scripts/analyze_sql_complexity.py --input <results-bundle>
"""
import argparse,json,csv,hashlib
from pathlib import Path
from collections import Counter
import sqlglot
from sqlglot import exp
ORDER=['Simple single-table','Single-table aggregation/grouping','One join','Multiple joins (2+)','Nested queries','Set operations / other']
def read(p):return [json.loads(l) for l in p.read_text().splitlines() if l.strip()]
def structure(sql):
 t=sqlglot.parse_one(sql,read='sqlite'); selects=list(t.find_all(exp.Select))
 nested=any(s.find_ancestor(exp.Select) is not None for s in selects)
 joins=max((len(s.args.get('joins') or []) for s in selects),default=0)
 aggregation=any(t.find_all(exp.AggFunc)) or t.find(exp.Group) is not None or t.find(exp.Having) is not None
 setop=any(t.find_all(exp.SetOperation))
 group=('Nested queries' if nested else 'Set operations / other' if setop else 'Multiple joins (2+)' if joins>=2 else 'One join' if joins==1 else 'Single-table aggregation/grouping' if aggregation else 'Simple single-table' if len(selects)==1 and len(list(t.find_all(exp.Table)))==1 and t.find(exp.Window) is None else 'Set operations / other')
 return dict(group=group,nested=nested,max_joins_per_select=joins,aggregation=bool(aggregation),set_operation=setop)
def run(src,out):
 rows=read(src/'data/processed/test.jsonl');base={r['id']:r for r in read(src/'final_runs/base/evaluation/scores.jsonl')};tuned={r['id']:r for r in read(src/'final_runs/selected/evaluation/scores.jsonl')}
 assert set(base)==set(tuned)=={r['id'] for r in rows}
 excluded=sorted(i for i in base if base[i]['execution_match'] is None or tuned[i]['execution_match'] is None)
 assert excluded==['dev-455','dev-456','dev-459']
 detail=[]
 for r in rows:
  i=r['id'];assert base[i]['reference']==tuned[i]['reference']==r['sql']
  detail.append(dict(id=i,db_id=r['db_id'],reference=r['sql'],**structure(r['sql']),execution_eligible=i not in excluded,base_execution=base[i]['execution_match'],selected_execution=tuned[i]['execution_match'],base_exact=base[i]['exact_match'],selected_exact=tuned[i]['exact_match']))
 def summarize(name,rs):
  valid=[r for r in rs if r['execution_eligible']];n=len(valid)
  bc=sum(r['base_execution'] for r in valid);tc=sum(r['selected_execution'] for r in valid)
  corrected=sum(not r['base_execution'] and r['selected_execution'] for r in valid);regressed=sum(r['base_execution'] and not r['selected_execution'] for r in valid)
  return dict(group=name,total_n=len(rs),execution_n=n,excluded_n=len(rs)-n,base_correct=bc,selected_correct=tc,base_execution_percent=100*bc/n,selected_execution_percent=100*tc/n,gain_pp=100*(tc-bc)/n,net_correct=tc-bc,corrected=corrected,regressed=regressed,base_exact_percent=100*sum(r['base_exact'] for r in rs)/len(rs),selected_exact_percent=100*sum(r['selected_exact'] for r in rs)/len(rs))
 groups=[summarize(g,[r for r in detail if r['group']==g]) for g in ORDER]
 assert sum(g['execution_n'] for g in groups)==1031
 assert sum(g['base_correct'] for g in groups)==570 and sum(g['selected_correct'] for g in groups)==710
 assert sum(g['corrected'] for g in groups)==201 and sum(g['regressed'] for g in groups)==61
 tags=[summarize('Any nested query',[r for r in detail if r['nested']]),summarize('Any query with 2+ joins in one SELECT',[r for r in detail if r['max_joins_per_select']>=2])]
 summary=dict(protocol='Post-hoc descriptive analysis of frozen held-out predictions, using shared 1,031 execution IDs; exact match uses all 1,034.',parser=f'sqlglot {sqlglot.__version__}',classification_source='Reference SQL only, SQLite dialect; all 1,034 queries parsed successfully.',groups_mutually_exclusive=True,classification_priority=['Nested SELECT inside another SELECT','Non-nested set operation','2+ joins within a SELECT','1 join','Aggregation/GROUP BY/HAVING without joins','One-table SELECT without those structures or a window','Other'],definitions={'Simple single-table':'One SELECT over one table, no joins/nesting/set operations/aggregation/grouping/window. Filters, DISTINCT, ordering and limits are allowed.','Multiple joins (2+)':'At least two join nodes in one SELECT; excludes nested and set-operation queries by precedence. Comma joins are represented as joins by the parser.','Nested queries':'A SELECT has another SELECT ancestor. Can also contain joins/aggregation.','Single-table aggregation/grouping':'No joins/nesting/set operations; contains aggregate function, GROUP BY or HAVING.','One join':'Exactly one join, excluding nested and set-operation queries; aggregation may also be present.','Set operations / other':'Non-nested UNION/INTERSECT/EXCEPT or residual structures.'},excluded_ids=excluded,groups=groups,overlapping_diagnostic_tags=tags,limitations=['Structural groups are project-defined, not official Spider difficulty levels.','Categories combine correlated SQL features and database domains; no causal claim about complexity.','Small groups and one training seed; no group significance/equivalence claim.','Post-hoc scoring analysis only; no new model selection, training or SQL execution.'],source_sha256={str(p.relative_to(src)):hashlib.sha256(p.read_bytes()).hexdigest() for p in [src/'data/processed/test.jsonl',src/'final_runs/base/evaluation/scores.jsonl',src/'final_runs/selected/evaluation/scores.jsonl']})
 out.mkdir(parents=True,exist_ok=True);(out/'sql_complexity_summary.json').write_text(json.dumps(summary,indent=2))
 for name,rs in [('sql_complexity_results.csv',groups),('sql_complexity_per_question.csv',detail)]:
  with (out/name).open('w',newline='') as f:
   w=csv.DictWriter(f,fieldnames=list(rs[0]));w.writeheader();w.writerows(rs)
 print(json.dumps(groups,indent=2))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--input',required=True,type=Path);p.add_argument('--output',type=Path,default=Path('analysis/final'));a=p.parse_args();run(a.input,a.output)
