"""Merge supplied read-only Hopper evidence into the AI-assisted annotation workbook.
No original predictions, references, sample membership, labels or scores are changed.
"""
import argparse,collections,hashlib,json,shutil
from pathlib import Path
from openpyxl import load_workbook
from openpyxl.styles import Font,PatternFill,Alignment
p=argparse.ArgumentParser();p.add_argument('--evidence',required=True);args=p.parse_args();root=Path(__file__).resolve().parents[1]/'analysis/final'
raw=Path(args.evidence);evidence=json.loads(raw.read_text());assert len(evidence)==11
assessment={
'dev-214':('adequate','model_defect_supported','The database has Airline=JetBlue Airways and Abbreviation=JetBlue. The abbreviation is valid; the error is counting airline rows rather than flights. Do not label JetBlue itself as an invalid stored literal.','No further stored-value check needed for this diagnosis.'),
'dev-448':('partial','insufficient_key_matched_evidence','winner_name samples contain combined names and players samples contain split first/last names. These are unrelated limited samples; they do not establish that joining by winner_id and concatenating names preserves the same winners for both years. Output shape differs, but semantic name-set equivalence remains unverified.','If resolving equivalence is necessary, compare the actual two-year intersection by player ID with winner_name, checking combined/split name normalization. Otherwise retain as unresolved representation ambiguity.'),
'dev-114':('adequate','model_defect_supported','France is CountryId=3 with CountryName=france; sampled car_makers.Country values are text identifiers such as 3. Comparing Country to France confuses foreign-key values with names. Join through COUNTRIES or use the correctly grounded identifier.','No further stored-value check needed for the key-versus-name diagnosis.'),
'dev-767':('adequate','model_defect_supported','Matching countrylanguage rows store English with capital E and include official/nonofficial statuses. The prediction uses lowercase english under the recorded default comparison. In addition to the definite COUNT countries versus SUM population error, this literal can fail to exclude English-speaking countries.','Stored spelling is established. Full prediction/reference results were not rerun in this diagnostic.'),
'dev-957':('adequate','model_defect_supported','The query for Virginia/VA returns only Virginia. The model substituted VA, which does not match the supplied stored representation. This supports the literal-normalization error relative to both wording and reference.','No further stored-value check needed for the Virginia versus VA issue.'),
'dev-361':('adequate','interpretation_still_ambiguous','The matching stored Paragraph_Text values are Korea without a trailing space. For both returned rows, LIKE korea is true and equality to Korea plus a trailing space is false. The measured mismatch is explained by whitespace/case conventions, but the quoted question includes that space, so intended normalization remains a wording issue.','Clarify whether the question literal should be normalized; further data is not needed to explain the observed predicate difference.'),
'dev-387':('adequate','reference_or_representation_issue_supported','Anne Walker has stored Hometown=Little Lever Urban District. The reference lowercase inequality evaluates true for her, while the model title-case inequality evaluates false. The model correctly excludes the named hometown; the reference keeps her. Treat this recorded failure as an observed reference-case artifact, not evidence of a model intent error.','Retain original scores. Document this reference issue rather than retrospectively tuning or changing the benchmark score.'),
'dev-578':('adequate','interpretation_still_ambiguous','There are 9 distinct current-address IDs and 8 distinct permanent-address IDs, and the sample shows different current/permanent values. The scope matters. The question asks to list addresses, while the reference counts current addresses. Database evidence cannot determine which answer type/scope the question intended.','Clarify list versus count and current versus permanent addresses with the author/instructor; keep the annotation unresolved.'),
'dev-362':('adequate','model_defect_supported','Both matching paragraph rows contain Korea and NULL Other_Details. Both LIKE korea and LIKE %Korea% evaluate true on these rows, so the pattern difference does not explain this mismatch here. The prediction returns paragraph text instead of the reference details attribute; that projection difference remains supported. The diagnostic does not test the effect of the extra Documents join.','No further value check needed for text versus NULL details. The reference includes/substring wording caveat remains documented.'),
'dev-756':('adequate','interpretation_still_ambiguous','Counting Asian country-language rows ranks Arabic first (15 rows). Ranking a single country percentage selects Dhivehi (100% in Maldives). These implement different popularity measures; the question does not define one. Neither diagnostic establishes population-weighted total speakers.','Clarify popularity as geographic spread, within-country percentage, or total speakers; further data alone cannot choose the intended definition.'),
'dev-287':('adequate','reference_or_representation_issue_supported','No duplicate shop names were returned. After reversing the prediction column order and ignoring row order, the two supplied count/name result multisets are identical. Thus the alternative grouping does not change answers in this database; the recorded failure is a strict output-column-order artifact. The question does not mandate column order.','No further database check needed for current-data equivalence up to column permutation. Do not claim the two formulations are equivalent on all possible database contents.')
}
assert set(evidence)==set(assessment)
for k,item in evidence.items():
 for check in item['checks']:
  assert 'error' not in check and 'database_error' not in check,(k,check)
  assert all(len(row)==len(check['columns']) for row in check['rows'])
# Directly validate the strongest conclusions against the uploaded evidence.
assert evidence['dev-214']['checks'][0]['rows']==[['JetBlue Airways','JetBlue']]
assert evidence['dev-114']['checks'][0]['rows']==[[3,'france']]
assert evidence['dev-957']['checks'][0]['rows']==[['Virginia']]
anne=next(r for r in evidence['dev-387']['checks'][0]['rows'] if r[0]=='Anne Walker');assert anne[-2:]==[1,0]
from collections import Counter
shop=evidence['dev-287']['checks'];assert shop[0]['rows']==[]
assert Counter(map(tuple,shop[1]['rows']))==Counter((r[1],r[0]) for r in shop[2]['rows'])
source=root/'semantic_review_40_CP_review.xlsx';wb=load_workbook(source);ws=wb['Annotations'];headers=[c.value for c in ws[1]]
extra=['database_evidence_status','evidence_review_result','database_evidence_notes','remaining_evidence_action']
for j,name in enumerate(extra,len(headers)+1):ws.cell(1,j,name)
rows=[]
for i in range(2,ws.max_row+1):
 r={k:ws.cell(i,j+1).value for j,k in enumerate(headers)};key=r['id']
 if key in assessment:
  state,result,note,action=assessment[key]
  for j,value in enumerate([state,result,note,action],len(headers)+1):ws.cell(i,j,value)
  if state=='adequate':ws.cell(i,headers.index('requires_database_check')+1,'no')
  if result in ['model_defect_supported','reference_or_representation_issue_supported']:
   ws.cell(i,headers.index('review_status')+1,'ai_evidence_reviewed');ws.cell(i,headers.index('second_pass_result')+1,result)
  ws.cell(i,headers.index('remaining_check')+1,action+' Student validation remains unrecorded.')
  r.update(database_evidence_status=state,evidence_review_result=result,database_evidence_notes=note,remaining_evidence_action=action)
 else:
  for j,value in enumerate(['not_requested','not_newly_checked','',''],len(headers)+1):ws.cell(i,j,value)
 rows.append(r)
for col,w in [('U',24),('V',48),('W',120),('X',100)]:ws.column_dimensions[col].width=w
for c in ws[1]:c.font=Font(bold=True,color='FFFFFF');c.fill=PatternFill('solid',fgColor='17365D');c.alignment=Alignment(wrap_text=True,vertical='center')
for row in ws.iter_rows(min_row=2,min_col=21,max_col=24):
 for c in row:c.alignment=Alignment(wrap_text=True,vertical='top')
ws.auto_filter.ref=ws.dimensions
# The original student-validation fields remain intentionally blank.
assert all(ws.cell(i,13).value is None for i in range(2,42))
for dv in ws.data_validations.dataValidation:
 dv.formula1='"ai_second_pass_reviewed,ai_evidence_reviewed,unresolved,student_confirmed,student_revised"'
checks=wb.create_sheet('Database evidence');checks.append(['case_id','database','diagnostic_query','columns','returned_rows','capped_or_limited','interpretation'])
for key,item in evidence.items():
 for check in item['checks']:
  checks.append([key,item['database'],check['query'],json.dumps(check['columns']),json.dumps(check['rows'],ensure_ascii=False),'SQL LIMIT may restrict the query; truncated=false only describes additional fetch truncation.',assessment[key][2]])
for col,width in [('A',14),('B',30),('C',100),('D',65),('E',100),('F',75),('G',120)]:checks.column_dimensions[col].width=width
checks.freeze_panes='C2';checks.auto_filter.ref=checks.dimensions
for row in checks:
 for c in row:c.alignment=Alignment(wrap_text=True,vertical='top')
for c in checks[1]:c.font=Font(bold=True,color='FFFFFF');c.fill=PatternFill('solid',fgColor='17365D')
counts=collections.Counter(x[1] for x in assessment.values());summary=wb['Summary'];summary.append([]);summary.append(['Database diagnostics received','11 cases; 17 successful read-only diagnostic queries supplied by CP from Hopper.'])
for key,value in counts.items():summary.append([key,value])
summary.append(['Evidence coverage','10 adequate for the stated value check; 1 partial (dev-448, unmatched name samples).'])
summary.append(['Scoring','No predictions, references, primary labels, sample membership, or model accuracy scores changed.'])
summary.append(['Human review','AI-assisted interpretation of supplied query output; no independent student sign-off is recorded.'])
for row in summary:
 for c in row:c.alignment=Alignment(wrap_text=True,vertical='top')
log=wb['Review log'];log.append(['Database evidence update','17 diagnostic query outputs reviewed. Targeted evidence supplied; not a rerun of all model/reference queries.'])
log.append(['Observed reference artifact','dev-387: stored title-case hometown makes reference lowercase inequality retain the excluded teacher.'])
log.append(['Observed representation artifact','dev-287: current-data results match after column permutation; exact evaluator column order differs.'])
output=root/'semantic_review_40_evidence_updated.xlsx';wb.save(output)
shutil.copyfile(raw,root/'annotation-value-checks.json')
result=dict(evidence_cases=11,diagnostic_queries=sum(len(x['checks']) for x in evidence.values()),query_errors=0,adequate_diagnostics=10,partial_diagnostics=['dev-448'],outcome_counts=dict(counts),assessment={k:dict(evidence_status=v[0],result=v[1],notes=v[2],next_action=v[3]) for k,v in assessment.items()},evidence_sha256=hashlib.sha256(raw.read_bytes()).hexdigest(),method='AI-assisted interpretation of user-supplied Hopper read-only diagnostics. No full evaluation re-execution or human validation.',scoring_unchanged=True,primary_labels_unchanged=True)
(root/'annotation_evidence_summary.json').write_text(json.dumps(result,indent=2)+'\n')
# Verify the saved workbook retains immutable source data and annotation membership.
old=load_workbook(source);new=load_workbook(output)
for i in range(2,42):
 for j in [1,2,3,4,5,6,7,8,9,11,13,14,15,16]:assert old['Annotations'].cell(i,j).value==new['Annotations'].cell(i,j).value
assert new['Database evidence'].max_row==18
print(json.dumps({k:v for k,v in result.items() if k!='assessment'},indent=2));print('Workbook saved and verified:',output)
