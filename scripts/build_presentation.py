"""Build the editable project presentation from verified analysis artifacts."""
import csv,json
from pathlib import Path
from pptx import Presentation
from pptx.util import Inches,Pt
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.chart.data import CategoryChartData
from pptx.enum.chart import XL_CHART_TYPE,XL_LABEL_POSITION,XL_LEGEND_POSITION,XL_TICK_MARK
ROOT=Path(__file__).resolve().parents[1];A=ROOT/'analysis/final';OUT=ROOT/'presentation';OUT.mkdir(exist_ok=True)
rows={r['run']:r for r in csv.DictReader((A/'validation_results.csv').open())};held=json.loads((A/'heldout_summary.json').read_text());annotations=json.loads((A/'semantic_annotation_summary.json').read_text())
R=Presentation();R.slide_width=Inches(13.333);R.slide_height=Inches(7.5)
INK='17352B';GREEN='167653';MINT='DCEDE2';BG='F5F8F6';GRAY='65776E';PALE='E4EBE6';WHITE='FFFFFF';RED='B6584D';GOLD='A67B24';FONT='Arial'
def rgb(h):return RGBColor.from_string(h)
def shape(s,x,y,w,h,fill,line=None,kind=MSO_SHAPE.ROUNDED_RECTANGLE):
 o=s.shapes.add_shape(kind,Inches(x),Inches(y),Inches(w),Inches(h));o.fill.solid();o.fill.fore_color.rgb=rgb(fill)
 if line:o.line.color.rgb=rgb(line)
 else:o.line.fill.background()
 if kind==MSO_SHAPE.ROUNDED_RECTANGLE:
  try:o.adjustments[0]=.12
  except Exception:pass
 return o
def text(s,x,y,w,h,value,size=20,color=INK,bold=False,align=PP_ALIGN.LEFT,font=FONT):
 o=s.shapes.add_textbox(Inches(x),Inches(y),Inches(w),Inches(h));tf=o.text_frame;tf.clear();tf.word_wrap=True
 tf.margin_left=tf.margin_right=Inches(.02);tf.margin_top=tf.margin_bottom=0
 for i,line in enumerate(str(value).split('\n')):
  p=tf.paragraphs[0] if i==0 else tf.add_paragraph();p.text=line;p.alignment=align;p.font.name=font;p.font.size=Pt(size);p.font.bold=bold;p.font.color.rgb=rgb(color);p.space_after=Pt(5)
 return o
def slide(title,kicker='CHETANA PATEL · TEXT-TO-SQL WITH QLORA',subtitle=None,dark=False):
 s=R.slides.add_slide(R.slide_layouts[6]);s.background.fill.solid();s.background.fill.fore_color.rgb=rgb(INK if dark else BG)
 text(s,.55,.28,12,.3,kicker,10,'ACC9BA' if dark else GRAY,True)
 if title:text(s,.55,.85,12.2,.8,title,32,WHITE if dark else INK,True)
 if subtitle:text(s,.58,1.62,12,.5,subtitle,16,'C4D8CC' if dark else GRAY)
 text(s,.58,7.13,11.7,.2,'Parameter-efficient fine-tuning · empirical study · custom evaluation',9,'ACC9BA' if dark else GRAY)
 text(s,12.05,7.08,.65,.3,str(len(R.slides)),11,'ACC9BA' if dark else GRAY,align=PP_ALIGN.RIGHT)
 return s
def note(s,value):s.notes_slide.notes_text_frame.text=value
def foot(s,value):text(s,.6,6.72,12.1,.34,value,11,GRAY)
def item(s,x,y,title,body,w=5.8):
 text(s,x,y,w,.38,title,21,INK,True);text(s,x,y+.49,w,.95,body,18,GRAY)
def card(s,x,y,w,h,title,value,detail,fill=WHITE):
 shape(s,x,y,w,h,fill);text(s,x+.22,y+.2,w-.44,.3,title,12,GRAY,True);text(s,x+.22,y+.65,w-.44,.8,value,38,GREEN,True);text(s,x+.22,y+1.55,w-.44,.8,detail,17,GRAY)
def table(s,x,y,width,headers,values,colfractions=None,rowh=.43,fontsize=15):
 fractions=colfractions or [1/len(headers)]*len(headers);tf=s.shapes.add_table(len(values)+1,len(headers),Inches(x),Inches(y),Inches(width),Inches(rowh*(len(values)+1))).table
 for c,f in zip(tf.columns,fractions):c.width=Inches(width*f)
 for i,row in enumerate([headers]+values):
  for j,v in enumerate(row):
   cell=tf.cell(i,j);cell.text=str(v);cell.margin_left=Inches(.12);cell.margin_right=Inches(.08);cell.margin_top=Inches(.07);cell.margin_bottom=Inches(.02);cell.fill.solid();cell.fill.fore_color.rgb=rgb(INK if i==0 else WHITE if i%2 else 'EAF1EC')
   for p in cell.text_frame.paragraphs:
    p.font.name=FONT;p.font.size=Pt(fontsize);p.font.bold=(i==0);p.font.color.rgb=rgb(WHITE if i==0 else INK)
 return tf
def chart(s,x,y,w,h,categories,series,colors=None,maxval=100,horizontal=False):
 d=CategoryChartData();d.categories=categories
 for name,values in series:d.add_series(name,values)
 c=s.shapes.add_chart(XL_CHART_TYPE.BAR_CLUSTERED if horizontal else XL_CHART_TYPE.COLUMN_CLUSTERED,Inches(x),Inches(y),Inches(w),Inches(h),d).chart
 c.has_legend=len(series)>1
 if c.has_legend:c.legend.position=XL_LEGEND_POSITION.BOTTOM;c.legend.include_in_layout=False;c.legend.font.name=FONT;c.legend.font.size=Pt(12)
 c.chart_style=10;c.category_axis.tick_labels.font.name=FONT;c.category_axis.tick_labels.font.size=Pt(14);c.value_axis.tick_labels.font.name=FONT;c.value_axis.tick_labels.font.size=Pt(11)
 c.value_axis.minimum_scale=0;c.value_axis.maximum_scale=maxval;c.value_axis.major_unit=20 if maxval==100 else 100 if maxval>100 else 2
 c.value_axis.has_major_gridlines=True;c.value_axis.major_gridlines.format.line.color.rgb=rgb(PALE);c.value_axis.major_tick_mark=XL_TICK_MARK.NONE;c.category_axis.major_tick_mark=XL_TICK_MARK.NONE
 c.plots[0].gap_width=65
 for i,ser in enumerate(c.series):
  ser.format.fill.solid();ser.format.fill.fore_color.rgb=rgb((colors or [GREEN,GRAY])[i%len(colors or [GREEN,GRAY])]);ser.format.line.fill.background()
  for pt in ser.points:
   pt.format.fill.solid();pt.format.fill.fore_color.rgb=rgb((colors or [GREEN,GRAY])[i%len(colors or [GREEN,GRAY])]);pt.format.line.fill.background()
 c.plots[0].has_data_labels=True;dl=c.plots[0].data_labels;dl.position=XL_LABEL_POSITION.OUTSIDE_END;dl.font.name=FONT;dl.font.size=Pt(14);dl.number_format='0.00' if maxval==100 else '0'
 return c
# 1
s=slide('',dark=True)
text(s,.65,1.05,11.8,1.85,'Small language model.\nMeasurable SQL improvement.',40,WHITE,True)
text(s,.68,3.05,11.4,.85,'Parameter-Efficient Fine-Tuning of a Small Language Model for\nText-to-SQL Generation with QLoRA: An Empirical Study',21,'D6E5DC')
text(s,.68,4.25,8,.55,'Chetana Patel · Solo project · George Mason University',19,'C4D8CC')
shape(s,.68,5.2,5.65,1.15,GREEN);text(s,.9,5.36,5.2,.75,'55.29% → 68.87%',36,WHITE,True)
text(s,6.7,5.29,5.45,1.05,'Held-out execution accuracy\nSame 1,031 eligible questions',21,'D6E5DC')
note(s,'Opening: I studied whether QLoRA could adapt a small open coder model for text-to-SQL. The headline is a 13.58 percentage-point gain on a common held-out execution subset. Say percentage points, not percent. This is the original Spider public-dev set reserved as our local test, and the metric is custom execution comparison, not official hidden-test or test-suite accuracy. Full exact match uses all 1,034 questions. Suggested main talk length: 10–15 minutes; slides after references are backup.')
# 2
s=slide('The task: translate intent into a database query',subtitle='A correct query must understand both the question and the schema.')
shape(s,.65,2.3,5.7,1.05,WHITE);text(s,.9,2.5,5.15,.6,'“How many students are in each department?”',22,INK,True)
shape(s,.65,3.6,5.7,1.55,WHITE);text(s,.9,3.84,5.15,1.1,'students(id, name, department)\nSchema identifies valid tables and columns.',19,GRAY)
shape(s,6.85,2.3,5.8,2.85,INK);text(s,7.1,2.55,5.3,1.8,'SELECT department, COUNT(*)\nFROM students\nGROUP BY department;',22,'CFEAAE',font='Courier New')
text(s,.8,5.7,11.8,.65,'Research question: can a small model improve without updating every base weight?',23,GREEN,True)
foot(s,'Illustrative example, not a recorded prediction. The experiment uses original Spider databases.')
note(s,'Explain that text-to-SQL is schema-conditioned generation, not free-form SQL guessing. The input includes a natural-language question plus database schema; the model predicts tokens forming a SQLite query. A syntactically valid query may still join the wrong tables or compute the wrong quantity. The example on this slide is hand-authored for explanation, not experimental evidence. The research goal is to improve a small model and quantify sensitivity to rank, placement, data size and prompts.')
# 3
s=slide('QLoRA: freeze the large model, train small updates',subtitle='LoRA supplies trainable low-rank updates; quantization reduces base-weight storage.')
for x,w,t,b in [(0.65,3.6,'Question + schema','Chat template\nTokenized input'),(4.65,3.65,'Frozen base model','Qwen2.5-Coder-1.5B\n4-bit NF4 + double quantization'),(8.72,3.95,'SQL completion','Greedy decoding\nMaximum 256 new tokens')]:
 shape(s,x,2.35,w,1.65,WHITE);text(s,x+.2,2.55,w-.4,.45,t,21,INK,True);text(s,x+.2,3.08,w-.4,.8,b,17,GRAY)
shape(s,4.8,4.32,3.35,.75,GREEN);text(s,4.98,4.52,3.0,.35,'Trainable A and B',17,WHITE,True)
text(s,.8,5.5,7.4,.65,'Wadapted = W₀ + (α/r) BA',30,GREEN,True)
text(s,8.7,5.36,3.9,.95,'Base weights stay frozen.\nNot all computation is 4-bit.',18,GRAY)
foot(s,'Methods: Hu et al. (2021), LoRA; Dettmers et al. (2023), QLoRA. α/r = 2 throughout this study.')
note(s,'LoRA expresses a weight update as BA, where A has shape r by d_in and B has shape d_out by r. Trainable parameters are r(d_in+d_out), instead of d_in*d_out for a full matrix. We keep alpha/r at 2 when varying rank. In QLoRA the base weights are stored in 4-bit NF4 with double quantization; computation uses a supported higher precision, and adapters are not simply 4-bit trainable base weights. Gradients still flow through operations involving the frozen base to train adapters. We did not invent LoRA/QLoRA; the contribution is the pipeline and empirical comparison.')
# 4
s=slide('Database-disjoint splits and a reproducible setup')
card(s,.65,2.1,3.85,2.4,'TRAINING','6,166','126 databases\n6,084 retained at full size')
card(s,4.75,2.1,3.85,2.4,'VALIDATION','834','14 databases\nUsed for model selection')
card(s,8.85,2.1,3.85,2.4,'RESERVED LOCAL TEST','1,034','20 databases\nOpened after selection')
text(s,.8,5.0,12,1.05,'GMU Hopper · Slurm batch jobs · NVIDIA A100 40 GB MIG\nSeed 42 · pinned model revision · data hashes and saved run metadata',21,INK)
foot(s,'Spider public dev is the reserved local test. Full-data training drops 82 examples over 2,048 tokens.')
note(s,'The source is original Spider, not Spider 2.0. Training/validation are split by database using seed 42, rather than splitting question paraphrases from the same database across sets. Public dev is held back as a local test, so do not call it the official hidden test. There are 6,166 selected training examples, of which 6,084 fit the training token budget. Pin model revision 2e1fd397ee46e1388853d2af2c993145b0f1098a. A 40 GB allocation is capacity provided, not measured consumption; peak PyTorch allocation was around 4.8–4.9 GiB and excludes some overhead.')
# 5
s=slide('Four controlled comparisons, one evaluation protocol')
table(s,.7,2.0,11.95,['Factor','Compared settings','Reference held fixed'],[
 ['Rank','8 / 16 / 32','Q/V · plain prompt · full data'],
 ['Placement','Q/V / all seven projections','Rank 16 · plain · full data'],
 ['Data fraction','25% / 50% / 100%','Rank 16 · Q/V · plain'],
 ['Prompt','Plain / structured','Rank 16 · Q/V · full data']],[.18,.35,.47],rowh=.65,fontsize=19)
text(s,.85,5.65,11.7,.55,'Each prompt also has a matching unfine-tuned baseline.',23,GREEN,True)
foot(s,'Three epochs; effective batch 16; learning rate 0.0002; checkpoint selected by validation token loss.')
note(s,'Explain what is controlled. We change one configuration factor at a time around the Q/V rank-16 plain full-data reference. The placement comparison necessarily changes trainable parameter count; it is not a pure isolated causal placement effect. Fixed epochs mean changing data fraction also changes optimizer updates. The prompt ablation changes instruction wording and formatting together. All comparisons use the same 834 validation question IDs. Matching structured and plain pretrained baselines distinguish prompt effects from fine-tuning effects. Seven trained configurations and two pretrained prompt baselines were completed.')
# 6
s=slide('Higher rank did not guarantee better execution',subtitle='Validation execution accuracy (%) · Q/V adapters · same 834 questions')
chart(s,.7,2.15,7.7,3.9,['Pretrained','Rank 8','Rank 16','Rank 32'],[('Execution',[52.6379,61.3909,61.6307,60.6715])])
shape(s,8.65,2.25,3.95,3.6,WHITE);text(s,8.9,2.5,3.4,.65,'Rank 8 vs rank 16',23,INK,True);text(s,8.9,3.35,3.35,2.0,'Half the trainable parameters.\nOnly 2 fewer correct queries.\nSingle-seed result; not proof of equivalence.',20,GRAY)
foot(s,'Trainable parameters: 1.09M / 2.18M / 4.36M. Rank 32 has the highest exact match among Q/V ranks (32.85%).')
note(s,'Ranks 8, 16 and 32 achieve execution accuracy 61.39%, 61.63% and 60.67%, or 512, 514 and 506 correct. Pretrained is 439. A larger adapter can fit training data more closely without improving held-out task correctness. Do not infer rank 16 is universally best from a single seed or that rank 8 is statistically equivalent. Rank 32 improves exact match to 32.85% but not execution; the two metrics measure different aspects. These are validation observations, not independent held-out evaluations for every rank.')
# 7
s=slide('Broader adapter placement won on validation',subtitle='Validation execution accuracy (%) · rank 16 · full data · plain prompt')
chart(s,.7,2.1,7.0,3.9,['Q/V projections','All seven projections'],[('Execution',[61.6307,64.0288])])
card(s,8.0,2.3,4.55,2.5,'GAIN OVER Q/V','+2.40 pp','20 more correct queries\n514 → 534 out of 834')
text(s,8.1,5.08,4.3,1.0,'But trainable capacity rises\n2.18M → 18.46M (8.47×).',20,GRAY)
foot(s,'All seven: q, k, v, o, gate, up, down projections. Selected before held-out inference.')
note(s,'The selected adapter places LoRA on all attention Q/K/V/O and MLP gate/up/down projections. It achieves validation exact match 35.01% and execution 64.03%, compared with 31.77% and 61.63% for Q/V rank 16. Selection used highest observed validation execution accuracy. Source metadata confirms 18,464,768 parameters versus 2,179,072. Placement and trainable capacity are coupled. Training time was about 129 minutes for all projections versus 86.6 minutes for Q/V in the supplied runs, with hardware/load differences also possible.')
# 8
s=slide('More data helped; a more elaborate prompt did not',subtitle='Validation execution accuracy (%) · rank-16 Q/V comparisons')
text(s,.8,2.0,5.6,.4,'Training-data fraction',22,INK,True)
chart(s,.65,2.55,5.9,3.35,['25%','50%','100%'],[('Execution',[56.9544,58.3933,61.6307])])
text(s,7.0,2.0,5.6,.4,'Prompt format',22,INK,True)
chart(s,6.8,2.55,5.9,3.35,['Plain','Structured'],[('Pretrained',[52.6379,52.0384]),('QLoRA',[61.6307,59.8321])],colors=[GRAY,GREEN])
foot(s,'Data-size runs also change update budgets: 285 / 570 / 1,140 steps. No prompt superiority is established.')
note(s,'Data-size execution rises 56.95%, 58.39%, 61.63%; retained examples are 1,521, 3,045 and 6,084. These are nested selected subsets under the same shuffle. At fixed epochs, data and update budget change together, so avoid saying dataset diversity alone caused the gain. Prompt results: plain pretrained 52.64%, structured pretrained 52.04%; plain adapted 61.63%, structured adapted 59.83%. Fine-tuning helps both formats, but adding explicit structure did not outperform plain instructions in this experiment.')
# 9
s=slide('The selected model improves on held-out databases',subtitle='Frozen selection: rank 16 · all seven projections · plain prompt')
chart(s,.65,2.15,7.35,3.75,['Execution (n=1,031)','Exact match (n=1,034)'],[('Pretrained',[55.28612997090203,26.20889748549323]),('Selected QLoRA',[68.86517943743938,43.7137330754352])],colors=[GRAY,GREEN])
card(s,8.35,2.35,4.25,2.55,'EXECUTION GAIN','+13.58 pp','570 → 710 correct\nSame 1,031 eligible questions')
text(s,8.5,5.2,3.95,.8,'Exact match gain:\n+17.50 percentage points',20,GREEN,True)
foot(s,'Three shared reference exclusions: two row-limit failures and one timeout. Custom local-test metrics, not official Spider scores.')
note(s,'This is the main result. Baseline execution is 570/1031=55.2861%; selected is 710/1031=68.8652%, giving 13.5790 percentage points. Exact match remains on all 1,034: 271 versus 452, or 26.21% versus 43.71%. Reference dev-455/dev-456 hit row cap in both evaluations; dev-459 timed out only in selected evaluation. We excluded the union from BOTH execution denominators, preserving original results. Configuration was frozen before opening this local-test set. No further tuning should use these outcomes.')
# 10
s=slide('The net gain contains both corrections and regressions',subtitle='Paired execution outcomes on the shared 1,031-question subset')
chart(s,.65,2.1,8.0,3.9,['Both correct','Corrected','Regressed','Both wrong'],[('Questions',[509,201,61,260])],maxval=600)
shape(s,8.95,2.3,3.6,3.5,WHITE);text(s,9.2,2.52,3.05,.7,'201 − 61 = 140',25,GREEN,True);text(s,9.2,3.4,3.05,1.9,'Improvement on 18/20 databases.\nTwo databases regress.\nThe benefit is not uniform.',19,GRAY)
foot(s,'Paired database-bootstrap 95% interval for gain: 9.53–17.97 pp; conditional on these fixed trained models.')
note(s,'201 baseline failures became correct, while 61 baseline successes became wrong. This supports a nuanced conclusion rather than saying all errors were improved. Both correct=509 and both wrong=260; these four cells sum to 1,031. Net gain is 140. Improvements occur on 18 databases; battle_death drops 62.5 to 56.25% (16 questions) and flight_2 drops 86.25 to 81.25% (80 questions). The 10,000-replicate paired bootstrap resamples 20 database clusters with replacement and recalculates question-weighted accuracy, seed 42. It does not estimate training-seed variability or reference-timeout uncertainty.')
# 11
s=slide('Training loss fell while validation loss increased',subtitle='All supplied runs had their lowest measured validation token loss at epoch 1.')
d=CategoryChartData();d.categories=['Epoch 1','Epoch 2','Epoch 3'];d.add_series('Q/V rank 16',[.2187745,.2482991,.2828218]);d.add_series('All projections rank 16',[.2244001,.2682384,.3327621])
c=s.shapes.add_chart(XL_CHART_TYPE.LINE_MARKERS,Inches(.75),Inches(2.15),Inches(7.1),Inches(3.9),d).chart;c.has_legend=True;c.legend.position=XL_LEGEND_POSITION.BOTTOM;c.legend.font.size=Pt(13);c.value_axis.minimum_scale=.20;c.value_axis.maximum_scale=.35;c.value_axis.major_unit=.05;c.value_axis.tick_labels.font.size=Pt(12);c.category_axis.tick_labels.font.size=Pt(14)
for ser,col in zip(c.series,[GRAY,GREEN]):ser.format.line.color.rgb=rgb(col);ser.format.line.width=Pt(3)
item(s,8.35,2.45,'Interpretation','Later epochs show overfitting.\nUse validation, not the last epoch.',w=4.2)
item(s,8.35,4.25,'Checkpoint selection','Configured to reload the lowest-validation-loss checkpoint.',w=4.2)
foot(s,'Loss is not SQL accuracy: the lowest loss across configurations did not identify the highest execution score.')
note(s,'The reference Q/V epoch losses are 0.2188,0.2483,0.2828; all-projection 0.2244,0.2682,0.3328. Meanwhile training losses continue declining. This is consistent with overfitting. Source config uses load_best_model_at_end=True with eval_loss. User directly verified reference checkpoint-381. The archive lacks adapter weights/checkpoint states, so selected saved-weight identity cannot be independently audited from it. Across configurations the all-projection minimum loss is worse than Q/V but SQL execution is higher. Token loss and downstream correctness are related but not interchangeable.')
# 12
s=slide('Remaining errors extend beyond SQL syntax',subtitle='AI-assisted annotation of 40 sampled executable mismatches, from 228 such failures')
table(s,.7,2.0,7.1,['Primary diagnosis','Cases / 40'],[
 ['Wrong table or column','11'],['Aggregation or grouping','7'],['Ambiguous / reference issue','8'],['Joins / filters / projection / set logic','3 each'],['Ordering or limit','2']],[.78,.22],rowh=.57,fontsize=18)
shape(s,8.2,2.05,4.35,3.8,WHITE);text(s,8.45,2.32,3.8,.7,'Database evidence matters',22,INK,True);text(s,8.45,3.17,3.8,2.3,'17 targeted checks across 11 cases.\nSome mismatches expose reference or output-format issues.\nStudent validation remains pending.',18,GRAY)
foot(s,'One primary label per case; secondary flags overlap. Sample frequencies are not percentages of all test failures.')
note(s,'Selected held-out common subset has 321 failures:92 schema errors,228 semantic mismatches,1 resource failure. The fixed 40-case simple random sample came ONLY from 228 executable semantic mismatches, not all failures. Primary labels: grounding11,aggregation7,ambiguity8,join3,filter3,projection3,setlogic3,ordering2. AI-assisted labels are not an independent human annotation study. Thirteen cases carry reference/wording flags. User ran 17 read-only database diagnostics for 11 cases; ten adequately address the stated value questions and one remains partial. Outcomes: five support model defects,two support reference/representation issues,three remain wording ambiguities,one lacks key-matched names evidence. Original scores are unchanged.')
# 13
s=slide('Real predictions reveal corrections and regressions')
shape(s,.7,2.0,5.85,3.85,WHITE);text(s,.95,2.2,5.3,.35,'CORRECTION · dev-659',12,GREEN,True);text(s,.95,2.75,5.25,.75,'“What are the names of poker players?”',22,INK,True);text(s,.95,3.75,5.2,1.6,'Baseline: selects all people.\nAdapter: joins people to poker_player.\nThe join restricts the answer population.',19,GRAY)
shape(s,6.8,2.0,5.85,3.85,WHITE);text(s,7.05,2.2,5.3,.35,'REGRESSION · dev-195',12,RED,True);text(s,7.05,2.75,5.25,.75,'“How many airlines are from USA?”',22,INK,True);text(s,7.05,3.75,5.2,1.6,'Baseline: correctly counts airlines.\nAdapter: counts airports instead.\nExecutable SQL can target the wrong entity.',19,GRAY)
foot(s,'Real saved held-out outputs. A separate reference-case artifact (dev-387) was supported by supplied database values.')
note(s,'These examples are actual stored predictions, not invented illustrations. dev-659 baseline SELECT Name FROM people fails; adapter joins poker_player and people on People_ID and passes. dev-195 baseline COUNT airlines WHERE Country=USA passes; adapter COUNT airports WHERE country=USA fails. Use these to explain schema grounding. Also discuss reference artifact dev-387 if asked: teacher Anne Walker has stored Little Lever Urban District; the model inequality excludes her as intended but the lowercase reference inequality keeps her. Keep benchmark scores intact and document the issue rather than redefining metrics to improve them.')
# 14
s=slide('What these results establish—and their limits')
item(s,.8,2.05,'Supported by this study','The validation-selected model improves on held-out databases under a shared scoring protocol.')
item(s,.8,4.05,'Not established','Universal superiority, multi-seed stability, or official Spider test-suite performance.')
item(s,7.0,2.05,'Coupled comparisons','Placement changes parameter count; data size changes the number of updates.',w=5.5)
item(s,7.0,4.05,'Evaluation caveats','Strict column order, duplicates, reference quality, time/row limits, and possible pretraining exposure.',w=5.5)
foot(s,'One training seed. Database bootstrap measures conditional sampling uncertainty, not training variability.')
note(s,'Explain limitations proactively. Training is single seed42; small differences between adapter ranks are not conclusively ordered. Full-data all-projection versus Q/V does not isolate placement because params differ8.47x. Fixed three epochs do not isolate data diversity from optimization steps. Public Spider dev may have been in pretrained corpora; data-disjoint fine-tuning evaluation does not prove no pretraining contamination. Custom exact match is token normalization, not official structural matching. Execution requires column order, multiset rows, and reference outer ORDER BY; coincidence on one database can yield a pass. No global numeric tolerance or official test suite. Student annotation validation and license audit remain pending.')
# 15
s=slide('Demo: make the model behavior visible',subtitle='Use actual recorded predictions for a reliable presentation.')
for i,(title_,body) in enumerate([('Choose a question','Show the schema and reference SQL.'),('Compare outputs','Pretrained versus selected adapter.'),('Explain the result','Include a correction and a regression.')]):
 x=.7+i*4.1;shape(s,x,2.15,3.85,2.4,WHITE);text(s,x+.2,2.4,3.4,.65,title_,23,INK,True);text(s,x+.2,3.25,3.4,1.0,body,19,GRAY)
text(s,.9,5.1,11.8,.8,'Query Lab: Recorded comparison → import the prepared showcase JSON',22,GREEN,True)
text(s,.9,6.05,11.8,.4,'Live inference is not connected. Verify sharing permissions and refresh site results before presenting.',16,GRAY)
note(s,'Demo URL: https://chetana-text2sql-lab.tallchar32.chatgpt.site . Site was created owner-private; professor access is not guaranteed until permissions are changed or explicit access is granted. The existing site has editable illustrative references plus recorded comparison JSON import. Load analysis/final/demo-comparison-showcase.json for 12 real cases including failures, or all.json for the full shared subset. It does not execute SQL or provide live model output. Some aggregate labels on the initial site still need final-results refresh. Demonstrate dev-659 then dev-195 and explain verdicts are recorded evaluation labels. Keep a recording or screenshots as fallback. Public hosting/sharing and dataset attribution must be checked.')
# 16
s=slide('Efficient adaptation produced a measurable gain',dark=True)
text(s,.75,2.1,7.7,1.0,'+13.58 percentage points',39,'CEE9B0',True)
text(s,.8,3.42,11.8,1.25,'Held-out execution: 55.29% → 68.87%\n201 corrections · 61 regressions · 140 net additional successes',25,WHITE)
text(s,.8,5.2,11.7,.9,'Takeaway: adapter capacity, placement, data, and evaluation choices all matter.',25,'C4D8CC')
note(s,'Close by returning to research question. Under our fixed protocol, fine-tuning clearly improved aggregate execution performance on the reserved database-disjoint local test. More rank did not consistently help; all projections won validation while using more trainable params; more data/update budget helped; structured prompt did not beat plain. Training often overfit after epoch1. The project supplies reproducible config/score evidence and transparent uncertainty, not a new QLoRA algorithm. Remaining work is student validation, final format/attribution, artifact backups, and verified demo access, not another required training run.')
# 17
s=slide('References and reproducibility',kicker='REFERENCES')
refs=[
('Dettmers et al. (2023) · QLoRA','https://arxiv.org/abs/2305.14314'),
('Hu et al. (2021) · LoRA','https://arxiv.org/abs/2106.09685'),
('Yu et al. (2018) · Spider','https://arxiv.org/abs/1809.08887'),
('Wolf et al. (2020) · Transformers','https://aclanthology.org/2020.emnlp-demos.6/'),
('Zhong et al. (2020) · Semantic evaluation with test suites','https://arxiv.org/abs/2010.02840'),
('Qwen model · PEFT · bitsandbytes','huggingface.co/Qwen/Qwen2.5-Coder-1.5B-Instruct · github.com/huggingface/peft')]
for i,(title_,url) in enumerate(refs):
 y=1.95+i*.66;text(s,.8,y,11.8,.3,title_,17,INK,True);text(s,.8,y+.32,11.8,.28,url,13,GRAY)
foot(s,'Code and artifacts: github.com/chetsp/text2sql-qlora (private). Analysis uses saved outputs; original scores are preserved.')
note(s,'Methods and dataset citations are distinct from our contribution. Transformers and PEFT supply model loading/training APIs; bitsandbytes supplies quantization and paged optimizer. Record exact software and model revisions for reproducibility. Repository artifacts include metrics, data hashes, sampling manifests, scripts, charts, report and demo examples. The analysis archive did not include model weights, checkpoint states, source train/validation JSONL or every environment.txt; back those up separately. Original Spider data is identified upstream as CC BY-SA4.0; complete attribution/license review before sharing derived content. Qwen model card terms and dependency licenses should also be retained.')
# 18 backup
s=slide('Backup · training and evaluation configuration',kicker='BACKUP · TECHNICAL DETAILS')
table(s,.7,1.9,11.95,['Setting','Value'],[
 ['Base model','Qwen2.5-Coder-1.5B-Instruct'],['Model revision','2e1fd397ee46e1388853d2af2c993145b0f1098a'],['Quantization','4-bit NF4; double quantization'],['LoRA','α = 2r; dropout 0.05; no bias adaptation'],['Optimization','LR 0.0002; 3 epochs; paged AdamW 8-bit'],['Batch','Microbatch 1 × accumulation 16 × 1 GPU'],['Labels / length','SQL-only loss; prompt/pad masked; max 2,048 tokens'],['Generation','do_sample=False; maximum 256 new tokens'],['Execution bounds','2-second VM deadline; 10,000-row cap']],[.23,.77],rowh=.44,fontsize=16)
foot(s,'Token-loss checkpoint selection; all seven trained configurations have their best recorded epoch loss at epoch 1.')
note(s,'Reference software: PyTorch2.6.0+cu124,Transformers4.51.3,PEFT0.15.2,Accelerate1.6.0,datasets3.5.0,bitsandbytes0.45.5. Effective batch may be smaller at final incomplete batch. Base quantization is not quantization-aware full-model training. prepare_model_for_kbit_training plus LoRA and gradient checkpointing are used. Prompt strings are passed through the chat template; input labels are masked -100. Sampling warnings simply indicate pretrained temperature/top-p/top-k settings are ignored under greedy generation. Official pinned model configuration has use_sliding_window=false; we did not independently compare attention backends.')
# 19 backup
s=slide('Backup · answers to likely questions',kicker='BACKUP · DISCUSSION')
questions=[('Why exact match and execution?','SQL strings can differ yet return the same result; execution can also match by coincidence.'),('Why did test accuracy exceed validation?','They contain different databases and difficulty distributions. This alone does not prove leakage.'),('Why not keep increasing rank?','More capacity can overfit; rank 32 did not improve execution in this run.'),('Why exclude three test questions?','Their reference execution failed. Both models use the same exclusion union.'),('Did AI annotations change the score?','No. They diagnose saved mismatches; primary labels and original predictions/scores remain preserved.')]
for i,(q,a) in enumerate(questions):
 y=1.95+i*.88;text(s,.8,y,11.8,.35,q,20,INK,True);text(s,.8,y+.39,11.7,.43,a,17,GRAY)
note(s,'Additional answers: Our main contribution is custom preparation/training/evaluation/analysis with open-source libraries, not a new model architecture. This is original Spider public dev held out from adaptation. Database-disjoint fine-tuning splits reduce schema leakage but do not exclude public pretraining exposure. Adapter placement benefits confound count/location; low-rank r controls matrix-update rank and parameter count, not number of layers. The claimed 13.58 gain is percentage points on a common1,031subset. Eight primary ambiguity labels among40do not establish that8allare dataset errors; they flag interpretation/reference issues for review. Two database-backed cases illustrate a reference-case error and column-order representation artifact. No multi-seed performance claim or live inference claim should be made.')
# Save with editable text, shapes, tables, charts and speaker notes.
R.core_properties.title='QLoRA Text-to-SQL — Empirical Study';R.core_properties.subject='Project presentation';R.core_properties.author='Chetana Patel';R.core_properties.keywords='QLoRA, LoRA, Spider, Text-to-SQL, GMU Hopper'
path=OUT/'text2sql-qlora-presentation.pptx';R.save(path)
# Machine-check bounds and notes on the saved file.
check=Presentation(path);assert len(check.slides)==19
for i,s in enumerate(check.slides,1):
 assert s.notes_slide.notes_text_frame.text.strip(),i
 for o in s.shapes:
  assert o.left>=0 and o.top>=0,(i,'negative bounds')
  assert o.left+o.width<=check.slide_width+Inches(.03),(i,'width overflow')
  assert o.top+o.height<=check.slide_height+Inches(.03),(i,'height overflow')
(OUT/'speaker-notes.txt').write_text('\n\n'.join(f'SLIDE {i}\n'+sl.notes_slide.notes_text_frame.text for i,sl in enumerate(check.slides,1)))
print('Created',path,'with',len(check.slides),'slides, editable charts and speaker notes.')
