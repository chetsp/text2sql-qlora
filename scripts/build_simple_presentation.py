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
# A short, plain-language version. The detailed deck remains unchanged.
s=slide('',dark=True)
text(s,.75,1.25,11.8,1.5,'Teaching a small AI model\nto write SQL',43,WHITE,True)
text(s,.8,3.15,11.6,.7,'Parameter-efficient fine-tuning with QLoRA',25,'C4D8CC')
text(s,.8,4.4,11.6,.6,'Chetana Patel · Solo project · George Mason University',21,'C4D8CC')
text(s,.8,5.6,11.6,.7,'Question + database schema → SQL query',29,'CEE9B0',True)
note(s,'Say: My project teaches a small existing language model to turn an English question into a SQL query. I used QLoRA, which lets us train small add-on weights while keeping the original model frozen. I tested whether it improves accuracy, which settings help, and what mistakes remain. The model is Qwen2.5-Coder-1.5B-Instruct. This short deck is intended for about 7–10 minutes. Keep the original detailed deck available for technical questions.')

s=slide('What problem am I solving?')
shape(s,.8,2.15,11.7,1.15,WHITE);text(s,1.05,2.45,11.1,.6,'“How many students are in each department?”',28,INK,True)
shape(s,.8,3.65,6.65,1.85,INK);text(s,1.05,3.93,6.1,1.4,'SELECT department, COUNT(*)\nFROM students\nGROUP BY department;',23,'CFEAAE',font='Courier New')
text(s,7.95,3.8,4.3,1.8,'The model must choose\nthe right tables, columns,\nand SQL operations.',25,GRAY)
foot(s,'Illustrative example. In the real experiments, questions and databases come from Spider.')
note(s,'Say: Someone asks a question in everyday language, but the database needs SQL. The model receives both the question and the database schema. The schema tells it which tables and columns exist. Writing SQL that runs is not enough: the query must also answer the intended question. This example is only an illustration, not a recorded model output. In the experiments I used the original Spider dataset with multiple database domains.')

s=slide('How does QLoRA help?',subtitle='Start with an existing model. Train a small addition instead of all its weights.')
for x,title_,body in [(0.8,'Existing model','Keep the base frozen.\nUse 4-bit storage.'),(4.9,'Small adapters','Train small weights.\nLearn from SQL pairs.'),(9.0,'Adapted model','Generate SQL for\nnew questions.')]:
 shape(s,x,2.5,3.6,2.6,WHITE);text(s,x+.22,2.8,3.15,.6,title_,25,INK,True);text(s,x+.22,3.7,3.15,1.1,body,21,GRAY)
text(s,.95,5.75,11.5,.6,'Less trainable memory, while still learning the task.',29,GREEN,True)
foot(s,'LoRA: low-rank adapters. QLoRA: LoRA combined with a quantized frozen base model. [1, 2]')
note(s,'Say: Full fine-tuning updates all the original model weights, which is expensive. LoRA trains small matrices that add a learned update to selected layers. QLoRA also stores the frozen base model in a compressed 4-bit representation. The base remains frozen; the adapters learn from SQL examples. Not every computation or adapter parameter is 4-bit. If asked about rank: it controls adapter capacity and parameter count. We compared ranks 8,16,32. Method references: Dettmers et al.2023 arxiv2305.14314; Hu et al.2021 arxiv2106.09685.')

s=slide('What did I build and run?')
item(s,.85,2.15,'A complete experiment pipeline','Prepare data → train adapters → generate SQL → evaluate results.',w=11.6)
item(s,.85,3.85,'A fair comparison','Compare the same pretrained model with and without fine-tuning.',w=11.6)
item(s,.85,5.5,'Separate evaluation data','Select settings on validation; test the frozen choice on unseen databases.',w=11.6)
foot(s,'GMU Hopper · A100 GPU · Spider · 6,166 selected training questions / 834 validation / 1,034 local test')
note(s,'Say: I assembled a pipeline using Transformers, PEFT and bitsandbytes for model loading and adapter training, with project code for data preparation,evaluation,experiments and analysis. Training ran on GMU Hopper with Slurm GPU jobs. The original Spider training data was split by database for validation. The public development set was kept as the local test until configuration selection. Full data has6,166selected examples,6,084retained after length filtering;834validation;1,034test. Source revision/data hashes help reproducibility. Do not call public dev the official hidden test. Effective batch is1times16accumulationtimes1GPU=16.')

s=slide('I compared four fine-tuning choices')
table(s,.8,2.05,11.7,['Choice','What changed?'],[
 ['Adapter size','Rank 8, 16, or 32'],['Adapter location','Q/V layers or all seven projections'],['Amount of training data','25%, 50%, or 100%'],['Prompt format','Plain instructions or structured tags']],[.36,.64],rowh=.76,fontsize=23)
text(s,1.0,6.05,11.2,.5,'The best validation setting was selected before final testing.',25,GREEN,True)
note(s,'Say: I tested four practical choices. Rank controls the size of the trainable low-rank update. Placement controls which projections get adapters. Data-size comparisons use nested subsets. Prompt comparison changes the instruction format and wording, with a matching pretrained baseline for each prompt. All use the same validation questions. All seven projections at rank16with a plain prompt had the highest observed validation execution accuracy64.03%. Placement increases parameter count, and more data at fixed epochs increases training steps, so these factors are partly confounded. The selected configuration was frozen before local-test inference.')

s=slide('Main result: more SQL queries were correct',subtitle='Held-out execution accuracy on the same 1,031 eligible questions')
chart(s,.8,2.2,7.0,3.8,['Before fine-tuning','After fine-tuning'],[('Execution accuracy (%)',[55.28612997090203,68.86517943743938])])
card(s,8.3,2.5,4.15,2.6,'IMPROVEMENT','+13.58 pp','570 → 710 correct queries\n140 additional successes')
foot(s,'Selected: rank 16, all projections, plain prompt. Three shared reference failures excluded. Custom local-test metric.')
note(s,'Say: On the final shared execution subset,the pretrained model answered570questions correctly,while the selected adapter answered710. Accuracy rose from55.29%to68.87%,or13.58percentage points. Three reference queries could not be evaluated within row/time limits;the union of these failures was excluded from BOTH execution scores,leaving1,031of1,034questions. Exact match on all1,034increased26.21%to43.71%. These are custom local-test results,not official Spider test-suite scores. One seed was trained;the result should not be presented as universally guaranteed.')

s=slide('What did the experiments teach me?')
item(s,.85,2.0,'Bigger adapters were not always better','Rank 8 nearly matched rank 16; rank 32 did not improve execution.',w=11.5)
item(s,.85,3.65,'More data and broader placement helped','All-projection adapters gave the best observed validation result.',w=11.5)
item(s,.85,5.3,'More training was not always better','Later epochs overfit; the best measured validation loss was at epoch 1.',w=11.5)
foot(s,'Single-seed observations. Data size also changes update budget; placement also changes parameter count.')
note(s,'Say: Rank8and16were very close:61.39%versus61.63%validation execution;rank32was60.67%. Rank8used half the trainable parameters ofrank16. With25%,50%,100%training data,the Q/V reference achieved56.95%,58.39%,61.63%. All-projections reached64.03%but used18.46million trainable parameters versus2.18million forQ/V. Structured prompt adapted accuracy59.83%was below plain61.63%. Later epochs consistently raised validation token loss while reducing training loss,suggesting overfitting. These observations should be discussed with parameter-count,update-budget,and single-seed limitations rather than causal certainty.')

s=slide('The model still makes mistakes')
shape(s,.8,2.0,5.7,2.5,WHITE);text(s,1.05,2.25,5.15,.5,'A real model mistake',25,INK,True);text(s,1.05,3.0,5.15,1.1,'Question: count USA airlines.\nPrediction: counts airports.',24,GRAY)
shape(s,6.85,2.0,5.7,2.5,WHITE);text(s,7.1,2.25,5.15,.5,'A scoring/reference issue',25,INK,True);text(s,7.1,3.0,5.15,1.1,'Same answer values, but\nreversed output columns.',24,GRAY)
text(s,1.0,5.2,11.2,1.0,'201 baseline failures corrected—but 61 baseline successes became wrong.',27,GREEN,True)
foot(s,'AI-assisted review of 40 sampled executable mismatches; student validation pending. Original scores stay unchanged.')
note(s,'Say: Improvement is not uniform. The model corrected201baselinefailures but also introduced61regressions;the net gain is140. The airlines-versus-airports example is real held-out dev-195. Separately,some mismatches expose evaluation conventions rather than definite failures to understand intent. We reviewed40sampled executable mismatches with AI assistance and17targeted database checks across11cases. Some reference questions/SQL are ambiguous or inconsistent. No independent human sign-off is implied. The experiment uses strict column order,duplicate counts,and bounded SQLite execution. Reference concerns were documented without editing original benchmark results.')

s=slide('Demo: compare the saved model outputs',subtitle='Anyone can open the public website without signing in.')
url='https://chetsp.github.io/text2sql-qlora/'
o=text(s,.85,2.15,11.7,.7,url,29,GREEN,True)
o.text_frame.paragraphs[0].runs[0].hyperlink.address=url
for i,(title_,body) in enumerate([('Choose a question','Open Recorded model demo.'),('Compare SQL','View pretrained and fine-tuned outputs.'),('Explain the result','Inspect schema and reference SQL.')]):
 x=.8+i*4.1;shape(s,x,3.5,3.65,2.2,WHITE);text(s,x+.2,3.75,3.2,.55,title_,23,INK,True);text(s,x+.2,4.58,3.2,.9,body,20,GRAY)
foot(s,'This website displays recorded predictions. It does not generate new SQL live or execute queries.')
note(s,'Demo plan: open the website,where12real saved examples load automatically. Show the poker-player names example dev-659:baseline selects all people,adapter correctly adds the poker-player join. Then show airlines-from-USA dev-195:baseline is correct,adapter regresses to airports. Explain that labels are recorded evaluation outcomes. Use the question selector,expand schema,and show reference SQL. Example walkthrough is hand-authored and can build a prompt but is not live inference. Do not claim arbitrary live questions are supported. Keep the full detailed deck as backup if the professor asks about evaluation denominators or the bootstrap interval.')

s=slide('Conclusion',dark=True)
text(s,.8,2.0,11.65,1.15,'QLoRA improved this small model’s\ntext-to-SQL performance.',35,WHITE,True)
text(s,.85,3.7,11.5,.8,'55.29% → 68.87% held-out execution accuracy',31,'CEE9B0',True)
text(s,.85,5.05,11.4,.85,'The strongest result comes with clear evaluation limits\nand an honest analysis of remaining errors.',24,'C4D8CC')
text(s,.85,6.35,11.4,.3,'Key references: QLoRA (Dettmers et al., 2023) · LoRA (Hu et al., 2021) · Spider (Yu et al., 2018)',12,'ACC9BA')
note(s,'Close: The main goal was achieved under our fixed single-seed protocol:parameter-efficient adaptation improved the small coder model on held-out databases. The study also shows that larger rank,longer training,or more elaborate instructions are not automatically better. The limitations are custom metrics,public benchmark exposure,one seed,coupled capacity/update budgets,and AI-assisted annotation pending independent validation. Core experiments and held-out testing are complete;retain adapters and source artifacts and finish final attribution/review requirements. References:Dettmers etal2023QLoRA https://arxiv.org/abs/2305.14314;Hu etal2021LoRA https://arxiv.org/abs/2106.09685;Yu etal2018Spider https://arxiv.org/abs/1809.08887;Wolf etal2020Transformers https://aclanthology.org/2020.emnlp-demos.6/. Qwen model:https://huggingface.co/Qwen/Qwen2.5-Coder-1.5B-Instruct. Software:Transformers,PEFT,Accelerate,datasets,bitsandbytes. Detailed citations and exact versions are in the report and original19-slide deck.')

# Short rehearsal scripts; detailed answers remain in the original deck.
plain_notes = {
4: "Say: I built an experiment pipeline using Hugging Face libraries for model loading and adapter training, with project scripts for data preparation, evaluation, and analysis. I ran it on GMU Hopper. The baseline and adapted model use the same base model and evaluation questions. Validation data helped choose the settings; the reserved local test was used only after selection. The split was by database to test new schemas. Full data has 6,166 selected training questions, 834 validation questions, and 1,034 local-test questions.",
5: "Say: I compared four choices: adapter rank, where the adapters are placed, how much training data is used, and the prompt format. The all-projections rank-16 adapter with a plain prompt gave the highest observed validation execution accuracy, 64.03%. I froze that choice before testing. Important limitation: changing placement also changes the number of parameters, and changing data size at fixed epochs changes the number of updates.",
6: "Say: This is the main result. The pretrained model answered 570 of the 1,031 eligible held-out questions correctly. The selected adapter answered 710 correctly. That is 55.29% versus 68.87%, a gain of 13.58 percentage points. Three reference queries failed evaluation limits, so the same three were excluded from both execution scores. Exact match across all 1,034 questions also improved, from 26.21% to 43.71%. These are custom local-test metrics from one seed.",
7: "Say: The experiments gave three useful lessons. First, rank 8 was almost as accurate as rank 16, so larger adapters were not automatically better. Second, accuracy rose with more data and the broader adapter placement performed best, although update budget and parameter count also changed. Third, training loss kept falling while validation loss increased after the first epoch. That suggests overfitting and supports choosing the best validation checkpoint rather than simply the final epoch.",
8: "Say: The model is better overall but still makes mistakes. In one real example, it counts airports when the question asks about airlines. Some saved failures also expose evaluation conventions, such as requiring a particular output-column order. Across the shared held-out subset, the adapter corrected 201 baseline failures but introduced 61 regressions. We inspected 40 sampled semantic mismatches with AI assistance and collected targeted database evidence. These annotations still need independent student validation; original scores were not changed."
}
for number, value in plain_notes.items():
 R.slides[number-1].notes_slide.notes_text_frame.text=value

R.core_properties.title='Text-to-SQL with QLoRA — Simple Presentation';R.core_properties.author='Chetana Patel';R.core_properties.subject='Short project presentation'
p=OUT/'text2sql-qlora-simple.pptx';R.save(p)
check=Presentation(p);assert len(check.slides)==10
for i,s in enumerate(check.slides,1):
 assert s.notes_slide.notes_text_frame.text.strip()
 for o in s.shapes:
  assert o.left>=0 and o.top>=0
  assert o.left+o.width<=check.slide_width+Inches(.03)
  assert o.top+o.height<=check.slide_height+Inches(.03)
(OUT/'simple-speaker-notes.txt').write_text('\n\n'.join(f'SLIDE {i}\n'+sl.notes_slide.notes_text_frame.text for i,sl in enumerate(check.slides,1)))
print('Created ten-slide simple deck; original detailed presentation unchanged.')
