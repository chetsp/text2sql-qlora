"""Fourteen-slide project deck following the user-supplied PDF outline.
Editable PowerPoint text, diagrams, charts and tables; original source topic is not reused.
"""
from pathlib import Path
from pptx import Presentation
from pptx.util import Inches,Pt
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE,MSO_CONNECTOR
from pptx.enum.text import PP_ALIGN
from pptx.chart.data import CategoryChartData
from pptx.enum.chart import XL_CHART_TYPE,XL_LABEL_POSITION,XL_LEGEND_POSITION,XL_TICK_MARK
from pptx.oxml.xmlchemy import OxmlElement
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'presentation';OUT.mkdir(exist_ok=True)
R=Presentation();R.slide_width=Inches(13.3333);R.slide_height=Inches(7.5)
BLUE='0073B9';NAVY='153F60';INK='151D25';GRAY='61707C';LIGHT='F1F6FA';LINE='B8CBD9';WHITE='FFFFFF';GREEN='278260';PURPLE='7356A4';GOLD='AD7928'
def rgb(c):return RGBColor.from_string(c)
def rect(s,x,y,w,h,color=LIGHT,line=None,round=True):
 o=s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE if round else MSO_SHAPE.RECTANGLE,Inches(x),Inches(y),Inches(w),Inches(h));o.fill.solid();o.fill.fore_color.rgb=rgb(color);o.line.fill.background()
 if line:o.line.color.rgb=rgb(line);o.line.width=Pt(1)
 if round:o.adjustments[0]=.1
 return o
def text(s,x,y,w,h,value,size=20,color=INK,bold=False,align=PP_ALIGN.LEFT):
 o=s.shapes.add_textbox(Inches(x),Inches(y),Inches(w),Inches(h));tf=o.text_frame;tf.clear();tf.word_wrap=True;tf.margin_left=tf.margin_right=Inches(.015);tf.margin_top=tf.margin_bottom=0
 for i,line in enumerate(str(value).split('\n')):
  p=tf.paragraphs[0] if i==0 else tf.add_paragraph();p.text=line;p.alignment=align;p.font.name='Arial';p.font.size=Pt(size);p.font.bold=bold;p.font.color.rgb=rgb(color);p.space_after=Pt(7)
 return o
def slide(title=None):
 s=R.slides.add_slide(R.slide_layouts[6]);s.background.fill.solid();s.background.fill.fore_color.rgb=rgb(WHITE)
 rect(s,0,0,13.333,.15,BLUE,round=False);rect(s,0,7.43,13.333,.07,NAVY,round=False)
 if title:text(s,.55,.43,12.2,.78,title,29,INK,True)
 text(s,11.9,7.02,.8,.25,f'{len(R.slides)}/14',10,GRAY,align=PP_ALIGN.RIGHT)
 return s
def foot(s,value):text(s,.6,6.79,11.8,.28,value,11,GRAY)
def note(s,value):s.notes_slide.notes_text_frame.text=value
def bullets(s,items,x=.7,y=1.7,w=11.7,size=23,gap=1.15):
 for i,item in enumerate(items):text(s,x,y+i*gap,w,.9,'•  '+item,size)
def arrow(s,x1,y1,x2,y2,color=BLUE,width=2):
 c=s.shapes.add_connector(MSO_CONNECTOR.STRAIGHT,Inches(x1),Inches(y1),Inches(x2),Inches(y2));c.line.color.rgb=rgb(color);c.line.width=Pt(width)
 tail=OxmlElement('a:tailEnd');tail.set('type','triangle');c._element.spPr.get_or_add_ln().append(tail);return c
def block(s,x,y,w,h,title,body='',color=LIGHT,stroke=LINE,ts=19,bs=16):
 rect(s,x,y,w,h,color,stroke);text(s,x+.13,y+.14,w-.26,.65,title,ts,NAVY,True,PP_ALIGN.CENTER)
 if body:text(s,x+.13,y+.85,w-.26,h-.9,body,bs,GRAY,align=PP_ALIGN.CENTER)
def chart(s,x,y,w,h,categories,series,colors=None,maximum=100,line=False):
 d=CategoryChartData();d.categories=categories
 for name,values in series:d.add_series(name,values)
 c=s.shapes.add_chart(XL_CHART_TYPE.LINE_MARKERS if line else XL_CHART_TYPE.COLUMN_CLUSTERED,Inches(x),Inches(y),Inches(w),Inches(h),d).chart;c.chart_style=10;c.has_legend=len(series)>1
 if c.has_legend:c.legend.position=XL_LEGEND_POSITION.BOTTOM;c.legend.font.size=Pt(12);c.legend.font.name='Arial'
 c.value_axis.minimum_scale=0 if not line else .20;c.value_axis.maximum_scale=maximum;c.value_axis.major_unit=20 if not line else .05;c.value_axis.tick_labels.font.size=Pt(11);c.category_axis.tick_labels.font.size=Pt(12);c.category_axis.major_tick_mark=XL_TICK_MARK.NONE;c.value_axis.major_tick_mark=XL_TICK_MARK.NONE
 c.value_axis.has_major_gridlines=True;c.value_axis.major_gridlines.format.line.color.rgb=rgb('E0E7EC')
 for i,ser in enumerate(c.series):
  color=(colors or [BLUE,GREEN])[i%len(colors or [BLUE,GREEN])];ser.format.line.color.rgb=rgb(color);ser.format.line.width=Pt(2.5)
  if not line:
   ser.format.fill.solid();ser.format.fill.fore_color.rgb=rgb(color)
   for pt in ser.points:pt.format.fill.solid();pt.format.fill.fore_color.rgb=rgb(color);pt.format.line.fill.background()
 if not line:
  c.plots[0].gap_width=65;c.plots[0].has_data_labels=True;lab=c.plots[0].data_labels;lab.position=XL_LABEL_POSITION.OUTSIDE_END;lab.font.size=Pt(13);lab.number_format='0.00'
 return c
def table(s,x,y,w,headers,rows,widths=None,size=18,rowh=.55):
 t=s.shapes.add_table(len(rows)+1,len(headers),Inches(x),Inches(y),Inches(w),Inches(rowh*(len(rows)+1))).table
 for c,f in zip(t.columns,widths or [1/len(headers)]*len(headers)):c.width=Inches(w*f)
 for i,row in enumerate([headers]+rows):
  for j,v in enumerate(row):
   cell=t.cell(i,j);cell.text=str(v);cell.margin_top=Inches(.08);cell.margin_left=Inches(.13);cell.margin_bottom=0;cell.fill.solid();cell.fill.fore_color.rgb=rgb(NAVY if i==0 else LIGHT if i%2 else WHITE)
   for p in cell.text_frame.paragraphs:p.font.name='Arial';p.font.size=Pt(size);p.font.bold=(i==0);p.font.color.rgb=rgb(WHITE if i==0 else INK)
 return t
# 1. Title
s=slide();rect(s,5.77,.7,1.8,1.35,LIGHT,BLUE);text(s,5.96,1.08,1.4,.5,'SQL',32,BLUE,True,PP_ALIGN.CENTER)
text(s,.8,2.48,11.75,1.55,'Parameter-Efficient Fine-Tuning of a Small Language Model\nfor Text-to-SQL Generation with QLoRA',29,INK,True,PP_ALIGN.CENTER)
rect(s,1.0,4.13,11.3,.015,NAVY,round=False)
text(s,2.0,4.65,9.3,.65,'Chetana Patel · Solo project',23,GRAY,align=PP_ALIGN.CENTER)
text(s,2.0,5.55,9.3,.7,'An Empirical Study\nGeorge Mason University',20,GRAY,align=PP_ALIGN.CENTER)
note(s,'The deck follows the user-supplied PDF outline, with new project content and editable diagrams/charts. Full title: Parameter-Efficient Fine-Tuning of a Small Language Model for Text-to-SQL Generation with QLoRA: An Empirical Study. Opening: I adapted Qwen2.5-Coder-1.5B-Instruct with QLoRA, compared practical fine-tuning choices, and evaluated a validation-selected model on reserved database schemas. These are original Spider local-test custom scores, not official hidden-test/test-suite results. Suggested length:10–15minutes.')
# 2. Table of contents
s=slide('Table of Contents')
bullets(s,['Introduction & Motivation','Problem Statement & Goal','Experiments & Labeled Dataset','Methods Overview: Baseline & QLoRA','Model Architecture: Training & Inference','Results, Conclusion & Training Setup'],y=1.55,size=24,gap=.77)
note(s,'Follow the outline in order: why text-to-SQL,what the goal is,where training/evaluation examples come from,how baseline and adapted model differ,the training/inference architecture,and results. Detailed configuration appears near the end so the main talk remains understandable. The final slide links to the public recorded demo.')
# 3. Introduction
s=slide('Introduction & Motivation')
bullets(s,['People ask questions in English; databases require SQL.','A model must understand both the question and the schema.','Full-model fine-tuning is expensive; small adapters offer an alternative.'],x=.7,y=1.55,w=7.55,size=22,gap=1.18)
block(s,8.65,1.65,3.85,1.3,'Question','How many students?',ts=21,bs=18)
arrow(s,10.58,3.0,10.58,3.47)
block(s,8.65,3.52,3.85,1.6,'Expected SQL','SELECT COUNT(*)\nFROM students;',ts=21,bs=19)
rect(s,.65,5.45,12.0,.92,'E8F2F8',NAVY);text(s,.88,5.65,11.5,.55,'Motivation: improve a small model without updating all base weights.',24,NAVY,True)
foot(s,'Illustrative SQL example. The experiments use original Spider schemas, questions, and SQLite databases.')
note(s,'Explain that SQL generation is not just fluent text:the schema constrains available tables/columns and joins. A query can execute successfully and still answer the wrong question. The small pretrained coder model already has SQL knowledge;the research studies task adaptation rather than training from scratch. LoRA trains low-rank updates and QLoRA adds frozen-base quantization. This illustrative COUNT example is not a recorded prediction.')
# 4. Problem
s=slide('Problem Statement & Goal')
bullets(s,['Input: a natural-language question and database schema.','Output: one SQLite query using the supplied tables and columns.','Challenge: correct joins, filters, grouping, and output semantics.'],y=1.6,size=23,gap=1.05)
text(s,.75,5.0,11.7,.4,'Our goal',25,NAVY,True)
text(s,.75,5.65,11.7,.8,'Build a QLoRA-adapted model that improves over the same pretrained model, then measure which choices matter.',25,INK)
note(s,'The main hypothesis is an accuracy improvement over the no-adapter version of the same quantized pretrained model. Secondary goals compare rank,placement,data fraction,prompt format,and remaining errors. Inputs include schema names,types,and relationships. Output is SQL only,generated greedily. The implementation uses Transformers,PEFT,bitsandbytes,Accelerate and datasets with custom preparation,evaluation and analysis. It is a solo empirical implementation project,not a new LoRA/QLoRA algorithm.')
# 5. Data collection
s=slide('Experiments & Labeled Dataset')
text(s,.75,1.45,11.8,.7,'Each labeled example: question + schema → reference SQL',25,NAVY,True)
table(s,.85,2.48,11.6,['Split','Questions','Databases','Purpose'],[['Training','6,166','126','Learn adapters'],['Validation','834','14','Choose settings'],['Reserved local test','1,034','20','Evaluate frozen choice']],[.25,.18,.18,.39],21,.68)
text(s,.85,5.5,11.5,.8,'Database-disjoint splits reduce schema leakage.\nFull-data training retains 6,084 examples after length filtering.',22,INK)
foot(s,'Spider public dev is reserved as the local test; it is not the official hidden test. Source: Yu et al. (2018).')
note(s,'Original Spider supplies question/reference SQL pairs,schemas,and SQLite databases. Seed42 database holdout creates training126andvalidation14databases,while publicdev20databases is reserved localtest. Full training selects6166andretains6084afterdropping82overlength examples at2048tokens. No train_others or originaltestfiles enter this protocol. Data hashes and pinned model revision are recorded. Database-disjoint fine-tuning evaluation does not rule out public-data exposure during model pretraining. Data percentages are selected subsets before filtering.')
# 6. Methods overview
s=slide('Methods Overview: Baseline & QLoRA')
rect(s,.6,1.55,12.1,1.85,WHITE,LINE);text(s,.85,1.72,11.6,.35,'Pretrained baseline — no adapter',21,NAVY,True)
for i,(t,b) in enumerate([('Question + schema','Same inputs'),('Chat template','Same formatting'),('Frozen Qwen 1.5B','No fine-tuning'),('Generated SQL','Evaluate results')]):
 x=.85+i*3.0;block(s,x,2.25,2.62,.87,t,'',ts=17);text(s,x+.06,3.14,2.5,.2,b,12,GRAY,align=PP_ALIGN.CENTER)
 if i<3:arrow(s,x+2.65,2.69,x+2.94,2.69)
rect(s,.6,3.87,12.1,2.02,WHITE,PURPLE);text(s,.85,4.04,11.6,.35,'Adapted model — frozen base + trainable low-rank updates',21,PURPLE,True)
for i,(t,b) in enumerate([('Labeled examples','Question/schema/SQL'),('Train adapters','Base stays frozen'),('Select checkpoint','Validation token loss'),('Generate SQL','Same scoring protocol')]):
 x=.85+i*3.0;block(s,x,4.61,2.62,.87,t,'',stroke=PURPLE,ts=17);text(s,x+.06,5.52,2.5,.22,b,12,GRAY,align=PP_ALIGN.CENTER)
 if i<3:arrow(s,x+2.65,5.05,x+2.94,5.05,PURPLE)
foot(s,'Fair comparison: identical base model, quantization, prompt format and greedy decoding within each matched comparison.')
note(s,'The baseline runs the same4-bitQwenbase without an adapter. The adapted model adds LoRA weights learned from completion examples. No base weights are updated. QLoRA uses NF4doublequantization;operations/adapterweightsare not all4-bit. Each prompt has a matching pretrained baseline. Training selects an epoch by lowest validation token loss;then config selection uses validation execution. Test comes after freezing selection. Within matched comparisons base,tokenization,prompt anddecoding remain consistent.')
# 7. Explicit architecture diagram
s=slide('Model Architecture: Training & Inference')
rect(s,.4,1.43,12.55,2.64,'F8FAFC',LINE);text(s,.62,1.58,11.9,.33,'A. TRAINING — only adapter weights are updated',18,PURPLE,True)
positions=[(.63,2.15,2.08),(2.98,2.15,2.02),(5.26,2.0,2.87),(8.42,2.15,1.84),(10.55,2.15,2.09)]
for (x,y,w),title in zip(positions,['Question + schema\n+ reference SQL','Chat template\nTokenize / mask','', 'Next-token\npredictions','SQL-only\nloss']):
 if title:block(s,x,y,w,1.15,title,ts=16)
rect(s,5.26,2.0,2.87,1.57,'EAF3F9',BLUE);text(s,5.4,2.12,2.58,.4,'Qwen 1.5B',19,NAVY,True,PP_ALIGN.CENTER)
rect(s,5.43,2.57,2.53,.36,'D7E4EE',round=False);text(s,5.48,2.63,2.43,.25,'Frozen 4-bit NF4 weights',12,NAVY,True,PP_ALIGN.CENTER)
rect(s,5.43,3.02,2.53,.36,'E9DFF7',round=False);text(s,5.48,3.08,2.43,.25,'Trainable LoRA A and B',12,PURPLE,True,PP_ALIGN.CENTER)
for a,b in [(2.73,2.94),(5.02,5.21),(8.15,8.37),(10.28,10.51)]:arrow(s,a,2.72,b,2.72)
# A reverse training path ends at the adapter, never at frozen base weights.
line=s.shapes.add_connector(MSO_CONNECTOR.STRAIGHT,Inches(11.59),Inches(3.33),Inches(11.59),Inches(3.76));line.line.color.rgb=rgb(PURPLE);line.line.width=Pt(1.5)
line=s.shapes.add_connector(MSO_CONNECTOR.STRAIGHT,Inches(11.59),Inches(3.76),Inches(6.7),Inches(3.76));line.line.color.rgb=rgb(PURPLE);line.line.width=Pt(1.5)
arrow(s,6.7,3.76,6.7,3.41,PURPLE,1.5);text(s,8.15,3.46,3.65,.25,'Loss updates adapters only',12,PURPLE)
rect(s,.4,4.34,12.55,2.05,'F8FAFC',LINE);text(s,.62,4.49,11.9,.33,'B. INFERENCE + OFFLINE EVALUATION — no weight updates',18,BLUE,True)
for (x,w),title in zip([(.63,2.08),(2.98,2.02),(5.26,2.87),(8.42,1.84),(10.55,2.09)],['New question\n+ schema','Same prompt\n+ tokenizer','Frozen base\n+ saved adapters','Greedy SQL\ngeneration','SQLite results\n+ exact match']):block(s,x,5.05,w,1.0,title,ts=16)
for a,b in [(2.73,2.94),(5.02,5.21),(8.15,8.37),(10.28,10.51)]:arrow(s,a,5.55,b,5.55)
foot(s,'Training uses SQL target tokens (prompt/pad labels masked). Offline scoring compares predicted and reference queries; website is recorded-only.')
note(s,'Walk left to right along TRAINING. Labeled input contains question,schema and referenceSQL during teacher forcing. The chattemplate/tokenizer constructs tokens and labels. Prompt/pad labels aremasked-100;SQL completion labels drive next-token cross-entropy. The frozen quantized base produces computations with trainable LoRA updates. DeltaW=(alpha/r)BA. Backprop passes through model operations but optimizer updates adapters only,notW0. The arrow returns to adapter weights. INFERENCE receives a new question/schema,loads the saved adapter on the same frozenbase,andgeneratesSQLgreedily with no training updates. SQLite evaluation is offline against benchmark databases,not an inherent model layer. Reference SQL must also be executed for resultcomparison;exactmatch normalizes tokens. The publicwebsite shows savedoutputs anddoesnot executeSQLorcallaliveLLM.')
# 8. Main heldout results
s=slide('Results: Held-Out Performance')
text(s,.7,1.45,12,.65,'Execution accuracy compares database answers; exact match compares SQL text.',22,INK)
chart(s,.65,2.35,7.7,3.8,['Execution · n=1,031','Exact match · n=1,034'],[('Pretrained',[55.28613,26.20890]),('Selected QLoRA',[68.86518,43.71373])],[GRAY,GREEN])
rect(s,8.8,2.65,3.9,2.8,'EDF6F1',GREEN);text(s,9.02,2.88,3.4,.45,'Execution gain',22,GREEN,True);text(s,9.02,3.55,3.4,.55,'+13.58 pp',32,GREEN,True);text(s,9.02,4.42,3.4,.8,'570 → 710 correct\n140 net additional successes',18,GRAY)
foot(s,'Shared execution subset excludes three reference failures. Single seed; custom local-test metrics, not official Spider scores.')
note(s,'Selected is rank16allprojectionsplain. Baseline570/1031=55.29%,selected710/1031=68.87%,gain13.58percentagepoints. Fullset exactmatch271/1034=26.21%vs452/1034=43.71%. Two referencequeries hitrowcap inbothruns;one timedout inselected. Excludetheunionof3fromboth executiondenominators. Config wasfrozenbeforetest. No tuning usedheldoutresults. Pairedoutcomes201corrected,61regressed,509bothcorrect,260bothwrong;18/20databasegains. Paireddatabasebootstrapinterval9.53–17.97ppconditionsonthesefixedmodelsanddoesnotmeasuretrainingseedvariability.')
# 9. Rank and placement
s=slide('Results: Adapter Rank & Placement')
text(s,.7,1.47,5.8,.4,'Adapter rank · Q/V',23,NAVY,True);text(s,7.05,1.47,5.6,.4,'Adapter placement · rank 16',23,NAVY,True)
chart(s,.55,2.16,6.1,3.65,['Rank 8','Rank 16','Rank 32'],[('Execution (%)',[61.3909,61.6307,60.6715])],[BLUE])
chart(s,6.8,2.16,6.0,3.65,['Q/V','All projections'],[('Execution (%)',[61.6307,64.0288])],[GREEN])
text(s,.8,6.03,5.65,.55,'Rank 8 nearly matches rank 16\nwith half the trainable parameters.',18,GRAY)
text(s,7.05,6.03,5.65,.55,'All projections win validation—but\ntrain 8.47× as many parameters.',18,GRAY)
foot(s,'Validation execution accuracy (%) · same 834 questions. Small differences have not been tested across training seeds.')
note(s,'Ranks8/16/32train1.09M/2.18M/4.36Mparametersandget512/514/506correctqueries. Higher rank doesnotmonotonicallyimproveexecution;rank32exactmatchishigher32.85%. PlacementQ/Vversusallsevenprojectionsincreases18.46Mparametersand64.03%validationexecutionversus61.63%. Bestobservedsettingselectionisnotaproofofuniversalsuperiority. Placementcountconfoundmustbeexplicit. alpha/rconstant2. One seed42meanssmallrankdifferencesmayvaryunderrepeatseeds.')
# 10. Data and prompts
s=slide('Results: Training Data & Prompt Format')
text(s,.7,1.47,5.8,.4,'Amount of training data',23,NAVY,True);text(s,7.05,1.47,5.65,.4,'Prompt format',23,NAVY,True)
chart(s,.55,2.16,6.1,3.65,['25%','50%','100%'],[('Execution (%)',[56.9544,58.3933,61.6307])],[BLUE])
chart(s,6.8,2.16,6.0,3.65,['Plain','Structured'],[('Pretrained',[52.6379,52.0384]),('QLoRA',[61.6307,59.8321])],[GRAY,GREEN])
text(s,.8,6.02,5.6,.6,'More data improved accuracy,\nbut also increased update counts.',18,GRAY)
text(s,7.05,6.02,5.6,.6,'Structured instructions did not\noutperform the plain prompt.',18,GRAY)
foot(s,'Rank-16 Q/V reference. Fixed three epochs; data-size runs use 285 / 570 / 1,140 optimizer steps.')
note(s,'Training selectedfractions25/50/100retain1521/3045/6084examples. Nestedsubsetssharethesame42shuffle. At3epochsupdatebudgets285/570/1140arecoupledwithdata. Plainpretrained52.64andadapted61.63;structuredpretrained52.04andadapted59.83. Eachpromptbenefitsfromadaptationrelativetoitsmatchingbaseline,butaddingstructureisnotautomaticallybetter. Promptwordingandtagformattingchangetogether. Thesearevalidationablationresults,nottestresultsforeveryconfiguration.')
# 11. Learning and errors
s=slide('Results: Overfitting & Remaining Errors')
text(s,.7,1.47,5.9,.45,'Validation token loss',23,NAVY,True)
chart(s,.55,2.2,6.2,3.65,['Epoch 1','Epoch 2','Epoch 3'],[('Q/V rank 16',[.2187745,.2482991,.2828218]),('All projections',[.2244001,.2682384,.3327621])],[GRAY,GREEN],maximum=.35,line=True)
rect(s,7.15,2.18,5.4,3.58,LIGHT,LINE);text(s,7.4,2.44,4.9,.55,'What still goes wrong?',23,NAVY,True)
text(s,7.4,3.25,4.9,2.0,'• Wrong tables or columns\n• Incorrect grouping or filters\n• Ambiguous questions/references\n• 61 regressions despite 201 corrections',20,INK)
text(s,.8,6.06,5.8,.5,'Later epochs overfit; choose checkpoints by validation loss.',18,GRAY)
foot(s,'Forty sampled semantic mismatches have AI-assisted labels; student validation pending. Original predictions/scores are unchanged.')
note(s,'Allsuppliedhistorieshaveminimumepochvalidationlossatepoch1whiletraininglosskeepsfalling,suggestingoverfit. Configrequestsload_best_model_at_endbasedoneval_loss;referencecheckpoint381wasexplicitlyverified. Selectedweightidentitycannotbeindependentlyconfirmedfromarchivewithoutweights/state.40simple-randomsemanticmismatchesfrom228showgrounding11,aggregation7,ambiguous8,join/filter/projection/setlogic3each,ordering2. TheseareAI-assistedlabelsandstudentvalidationpending.17read-onlydiagnosticssupportfivemodeldefectsandtworeference/representationissues,leavethreewordingambiguitiesandonepartialevidencecase. Actualreferenceissue:AnneWalkerhometowncase. Otherfailuresincludechoosingairportsinsteadofairlines. Keepstrictcolumnorderandreferencequalityinlimitations.')
# 12. Conclusion
s=slide('Conclusion')
bullets(s,['QLoRA improved the small model on reserved database schemas.','The selected adapter gained 13.58 percentage points in execution accuracy.','Higher rank, longer training, and structured prompts were not always better.','Results need context: one seed, custom metrics, and imperfect references.'],y=1.65,size=24,gap=1.1)
note(s,'Closethemainargument:themainhypothesisissupportedwithinthissingle-seedprotocol. Validationselectionisallprojectionrank16plain;heldoutgain55.29to68.87executionand26.21to43.71exactmatch. Databasesareexcludedfromfine-tuningbutpublicpretrainingcontaminationcannotberuledout. Futureextensions:repeatseeds,matchedparameterplacement,matchedupdatesdata-sizecomparison,officialtest-suiteevaluation,and7Bmodel. Theyareoptionalnotcompleted. Theprojectimplementsend-to-endtraining/evaluation/analysisandarecordedpublicdemo.')
# 13. Training setup, matching source appendix.
s=slide('Detailed Information (Training Setup)')
table(s,.85,1.8,11.6,['Setting','Value'],[
 ['Model','Qwen2.5-Coder-1.5B-Instruct · pinned revision'],['Quantization','4-bit NF4 with double quantization; frozen base'],['LoRA','Rank 8/16/32; α = 2r; dropout 0.05'],['Optimizer / learning rate','Paged AdamW 8-bit / 0.0002'],['Batch / epochs','Microbatch 1 × accumulation 16 × 1 GPU / 3 epochs'],['Loss / training length','SQL-only cross-entropy / maximum 2,048 tokens'],['Checkpoint / generation','Lowest validation loss / greedy, max 256 new tokens'],['Execution evaluation','Read-only SQLite; 2-second VM deadline; 10,000-row cap']],[.32,.68],17,.5)
foot(s,'Methods: Hu et al. (2021), LoRA; Dettmers et al. (2023), QLoRA. Code: github.com/chetsp/text2sql-qlora')
note(s,'Pinrevision2e1fd397ee46e1388853d2af2c993145b0f1098a. Pytorch2.6.0+cu124,Transformers4.51.3,PEFT0.15.2,Accelerate1.6.0,datasets3.5.0,bitsandbytes0.45.5. NF4/doublequantizationdoesnotmakeallcomputation4-bit. Effectivebatch16exceptpossibleincompletefinalbatch. Sourcedependencies/citations:Dettmers2023 https://arxiv.org/abs/2305.14314;Hu2021 https://arxiv.org/abs/2106.09685;Yu2018 https://arxiv.org/abs/1809.08887;Wolf2020 https://aclanthology.org/2020.emnlp-demos.6/;Zhong2020 https://arxiv.org/abs/2010.02840;Qwenhttps://huggingface.co/Qwen/Qwen2.5-Coder-1.5B-Instruct. Publicdata/test-collisionlimitationsandsoftwarewarningsarediscussedinreport. LoRAparameters18.46Mallprojectionversus2.18MQ/V.')
# 14. Thanks with useful demo handoff.
s=slide('Thank You!')
text(s,.85,1.7,7.6,.75,'Questions & Demo',35,NAVY,True)
url='https://chetsp.github.io/text2sql-qlora/'
o=text(s,.85,3.0,7.7,.7,url,25,BLUE,True);o.text_frame.paragraphs[0].runs[0].hyperlink.address=url
text(s,.85,4.18,7.35,1.7,'1. Select a recorded question.\n2. Compare pretrained and fine-tuned SQL.\n3. Inspect the schema and reference query.',22,INK)
qr=OUT/'assets/text2sql-demo-qr.png';assert qr.is_file();s.shapes.add_picture(str(qr),Inches(9.1),Inches(2.37),width=Inches(2.85),height=Inches(2.85));text(s,9.0,5.54,3.1,.5,'Scan to open the demo',17,GRAY,align=PP_ALIGN.CENTER)
foot(s,'Public recorded demo. No live model inference or SQL execution is connected. Dataset excerpts retain Spider attribution.')
note(s,'Demoispublicwithnosignin.12realrecordedcasesarecuratedtoshow4corrections,3regressions,3persistentfailures,2sharedsuccesses. Showdev659pokerplayerjoincorrectionthen dev195airlines/airportsregression. Expandquestion/schema/reference. NoarbitrarylivequestionsorgeneratedSQLfromthewebsite;editableexamplesbuildpromptsonly. DatasetreferenceexcerptsareSpiderYu2018CCBY-SA4.0. Finishwithquestions,usingarchitecturetoexplainfrozenweightsversustrainableadaptersandtrainingversusgreedyinference. OriginalbenchmarkoutputsarenotchangedbyAIassistedannotations.')
# Clear, readable rehearsal notes for major explanation slides.
R.slides[6].notes_slide.notes_text_frame.text='''Explain the two phases separately. During training, each example includes the question, schema, and reference SQL. The model receives teacher-forced tokens. Prompt and padding labels are masked, so only SQL completion tokens contribute to cross-entropy loss. The base weights are frozen and stored in 4-bit NF4 form. LoRA matrices A and B add low-rank updates; gradients flow through model computations, but the optimizer changes adapter weights only. The purple feedback path ends at the adapters, not the frozen weights. At inference, the input is only a new question and schema. Load the saved adapter on the same base and generate tokens greedily with no weight updates. Offline evaluation executes predicted and reference SQL on read-only SQLite and compares their results; exact match compares normalized SQL tokens. This evaluator is part of the research pipeline, not the live demo website. The website displays saved outputs. If asked about the LoRA equation: W = W0 + (alpha/r)BA, with W0 frozen and rank r controlling adapter capacity.'''

# Readable rehearsal notes for non-architecture sections.
plain_notes = {
5: "Original Spider provides questions, schemas, reference SQL and SQLite databases. With seed 42, its training databases are split into 126 training databases and 14 validation databases. Public dev, covering 20 more databases, is reserved as the local test. Full-data training selects 6,166 examples, retaining 6,084 after dropping 82 that exceed 2,048 tokens. Validation has 834 questions; test has 1,034. Data hashes and the model revision are recorded. Database-disjoint fine-tuning splits do not rule out exposure to this public benchmark during base-model pretraining.",
6: "The baseline uses the same quantized pretrained model without an adapter. The adapted model adds LoRA weights learned from the labeled examples. QLoRA uses a frozen NF4 base with double quantization; this does not mean every computation is 4-bit. Use a matching pretrained baseline for each prompt. Each training run selects the checkpoint with lowest validation token loss. The final configuration is chosen using validation execution accuracy. Inference on the reserved test happens after that choice is frozen.",
8: "Main result: baseline execution is 570/1,031 = 55.29%; selected execution is 710/1,031 = 68.87%. The gain is 13.58 percentage points. Full-set exact match is 271/1,034 = 26.21% versus 452/1,034 = 43.71%. Two reference queries hit the row cap and a third timed out in one run. Both execution scores exclude the union of these three IDs. Selection was frozen before test inference. Paired outcomes are 201 corrections and 61 regressions, with a net gain of 140. A database-cluster bootstrap gives a 9.53–17.97 point interval conditional on these fixed runs; it does not measure training-seed variability.",
9: "Ranks 8, 16 and 32 use 1.09M, 2.18M and 4.36M trainable parameters and achieve 512, 514 and 506 correct validation queries. Larger rank did not monotonically improve execution. Rank 32 has higher exact match, 32.85%, despite lower execution. All seven attention/MLP projections with rank 16 yield 64.03% validation execution versus 61.63% for Q/V. However, trainable parameters rise to 18.46M, so this is not a pure placement effect. One seed cannot establish a definitive general ranking.",
10: "The 25%, 50% and 100% data subsets retain 1,521, 3,045 and 6,084 examples. They share the same seeded shuffle. At three epochs, their optimizer-step budgets also increase: 285, 570 and 1,140. Therefore, more data and more optimization are coupled. Plain pretrained and adapted execution scores are 52.64% and 61.63%; structured scores are 52.04% and 59.83%. Fine-tuning helps both prompt forms, but extra structure is not automatically better. Template wording and formatting change together.",
11: "All supplied runs have their lowest measured validation token loss at epoch 1, while training loss continues declining. This suggests overfitting. Best-validation-loss reloading is configured, and the Q/V reference checkpoint was explicitly verified; the analysis archive lacks selected weights/state for independent confirmation. The 40-case sample comes only from 228 executable semantic mismatches. Labels are AI-assisted, not independently human-validated. Seventeen targeted database diagnostics across 11 cases support five model defects and two reference/representation issues; three remain ambiguous and one has partial evidence. Original accuracy scores are unchanged.",
12: "The main hypothesis is supported under the fixed single-seed protocol: the selected adapter improves held-out execution by 13.58 percentage points. Rank, data, placement, prompt and training duration do not have simple universally monotonic effects. Limitations include one training seed, public benchmark exposure, custom metrics, reference errors, and capacity/update-budget confounds. Optional follow-ups are seed repeats, matched-parameter placement, matched-update data-size runs, official test-suite evaluation and a 7B comparison. They are not silently claimed as completed.",
13: "Pinned model revision: 2e1fd397ee46e1388853d2af2c993145b0f1098a. Software: PyTorch 2.6.0+cu124; Transformers 4.51.3; PEFT 0.15.2; Accelerate 1.6.0; datasets 3.5.0; bitsandbytes 0.45.5. QLoRA does not make all computation or adapter weights 4-bit. Effective batch is 16, except a possible incomplete final batch. References: Dettmers et al. (2023), QLoRA, https://arxiv.org/abs/2305.14314; Hu et al. (2021), LoRA, https://arxiv.org/abs/2106.09685; Yu et al. (2018), Spider, https://arxiv.org/abs/1809.08887; Wolf et al. (2020), Transformers, https://aclanthology.org/2020.emnlp-demos.6/; Zhong et al. (2020), test-suite evaluation, https://arxiv.org/abs/2010.02840. Model: https://huggingface.co/Qwen/Qwen2.5-Coder-1.5B-Instruct.",
14: "Open the public GitHub Pages URL or scan the QR code. Twelve curated recorded cases load automatically; they are explanatory examples, not a random accuracy sample. Show dev-659 (poker-player join correction), then dev-195 (airline versus airport regression). Expand schema and reference SQL. The site does not call a live model or execute queries. Editable examples build prompts only. Spider-derived excerpts retain Yu et al. attribution and CC BY-SA 4.0 terms. Finish by emphasizing measured improvement alongside the documented limits."
}
for number,value in plain_notes.items(): R.slides[number-1].notes_slide.notes_text_frame.text=value

R.core_properties.title='QLoRA Text-to-SQL — Academic Outline Presentation';R.core_properties.author='Chetana Patel';R.core_properties.subject='Fourteen-slide presentation following supplied PDF outline with editable architecture diagram'
path=OUT/'text2sql-qlora-academic-outline.pptx';R.save(path)
check=Presentation(path);assert len(check.slides)==14
for i,s in enumerate(check.slides,1):
 assert s.notes_slide.notes_text_frame.text.strip()
 for o in s.shapes:
  assert o.left>=0 and o.top>=0 and o.left+o.width<=check.slide_width+Inches(.03) and o.top+o.height<=check.slide_height+Inches(.03),(i,'out of bounds')
(OUT/'academic-outline-speaker-notes.txt').write_text('\n\n'.join(f'SLIDE {i}\n'+s.notes_slide.notes_text_frame.text for i,s in enumerate(check.slides,1)))
print('Created 14 slides, editable training/inference architecture, six native charts, and speaker notes.')
