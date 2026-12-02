"""Build a nine-slide project deck following the user-supplied outline and visual style.
The source topic, authors, model claims, image-based results and QR code are replaced.
"""
from pathlib import Path
from pptx import Presentation
from pptx.util import Inches,Pt
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE,MSO_CONNECTOR
from pptx.enum.text import PP_ALIGN
from reportlab.graphics.barcode.qr import QrCodeWidget
from PIL import Image
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'presentation';OUT.mkdir(exist_ok=True);(OUT/'assets').mkdir(exist_ok=True)
R=Presentation();R.slide_width=Inches(13.333333);R.slide_height=Inches(7.5)
BG='0B1020';CARD='142039';PANEL='172438';LINE='2B3B55';WHITE='F4F7FD';TEXT='A9B8D0';CYAN='4DD3E8';PURPLE='B8A0FF';GREEN='8CE0B4'
def rgb(x):return RGBColor.from_string(x)
def box(s,x,y,w,h,fill=CARD,line=None):
 o=s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE,Inches(x),Inches(y),Inches(w),Inches(h));o.fill.solid();o.fill.fore_color.rgb=rgb(fill);o.line.fill.background()
 if line:o.line.color.rgb=rgb(line)
 o.adjustments[0]=.12;return o
def text(s,x,y,w,h,value,size=20,color=WHITE,bold=False,align=PP_ALIGN.LEFT):
 o=s.shapes.add_textbox(Inches(x),Inches(y),Inches(w),Inches(h));tf=o.text_frame;tf.clear();tf.word_wrap=True;tf.margin_left=tf.margin_right=Inches(.015);tf.margin_top=tf.margin_bottom=0
 for i,line in enumerate(str(value).split('\n')):
  p=tf.paragraphs[0] if i==0 else tf.add_paragraph();p.text=line;p.alignment=align;p.font.name='Arial';p.font.size=Pt(size);p.font.bold=bold;p.font.color.rgb=rgb(color);p.space_after=Pt(5)
 return o
def slide(section,title):
 s=R.slides.add_slide(R.slide_layouts[6]);s.background.fill.solid();s.background.fill.fore_color.rgb=rgb(BG)
 if section:
  text(s,.65,.35,10,.25,section,10,CYAN,True);text(s,.65,.83,12,.7,title,30,WHITE,True)
  line=s.shapes.add_connector(MSO_CONNECTOR.STRAIGHT,Inches(.65),Inches(1.64),Inches(12.65),Inches(1.64));line.line.color.rgb=rgb(LINE)
 text(s,11.7,7.08,1,.2,f'{len(R.slides):02d} / 09',10,TEXT,align=PP_ALIGN.RIGHT)
 return s
def note(s,value):s.notes_slide.notes_text_frame.text=value
def footer(s,value):text(s,.75,6.64,11.75,.3,value,11,TEXT)
def pipeline(s,names):
 text(s,.75,2.57,8,.27,'EXPERIMENT PIPELINE',11,CYAN,True)
 for i,name in enumerate(names):
  x=.72+i*3.0;box(s,x,3.05,2.7,.85);text(s,x+.10,3.24,2.5,.52,name,17,WHITE,True,PP_ALIGN.CENTER)
  if i<3:text(s,x+2.73,3.29,.24,.35,'›',22,CYAN,True,PP_ALIGN.CENTER)
def method_slide(section,title,subtitle,stages,steps,why,foots):
 s=slide(section,title);text(s,.7,1.94,11.8,.45,subtitle,18,TEXT)
 pipeline(s,stages);box(s,.73,4.2,7.45,2.14,PANEL,LINE);box(s,8.38,4.2,4.2,2.14,PANEL,LINE)
 text(s,.96,4.4,6.9,.28,'HOW IT WORKS',11,CYAN,True);text(s,.96,4.85,6.93,1.35,steps,17,WHITE)
 text(s,8.59,4.4,3.7,.28,'WHY COMPARE IT?',11,PURPLE,True);text(s,8.59,4.87,3.72,1.3,why,17,WHITE)
 footer(s,foots);return s
def table(s,x,y,w,headers,rows,widths,size=18,rowh=.55):
 t=s.shapes.add_table(len(rows)+1,len(headers),Inches(x),Inches(y),Inches(w),Inches(rowh*(len(rows)+1))).table
 for c,f in zip(t.columns,widths):c.width=Inches(w*f)
 for i,row in enumerate([headers]+rows):
  for j,v in enumerate(row):
   c=t.cell(i,j);c.text=str(v);c.fill.solid();c.fill.fore_color.rgb=rgb('20314C' if i==0 else CARD if i%2 else PANEL);c.margin_left=Inches(.14);c.margin_top=Inches(.1);c.margin_bottom=0
   for p in c.text_frame.paragraphs:p.font.name='Arial';p.font.size=Pt(size);p.font.bold=(i==0);p.font.color.rgb=rgb(CYAN if i==0 else WHITE)
 return t
# 1. Minimal title slide, matching the supplied outline.
s=slide(None,None)
text(s,.7,1.7,11.95,1.55,'Parameter-Efficient Fine-Tuning\nfor Text-to-SQL with QLoRA',36,WHITE,True,PP_ALIGN.CENTER)
text(s,1.1,3.55,11.1,.6,'An empirical study with Qwen2.5-Coder-1.5B-Instruct',22,TEXT,align=PP_ALIGN.CENTER)
text(s,2.3,4.45,8.7,.55,'Chetana Patel · Solo project',23,WHITE,align=PP_ALIGN.CENTER)
text(s,2.3,5.18,8.7,.4,'George Mason University · GMU Hopper',17,TEXT,align=PP_ALIGN.CENTER)
note(s,'This deck follows the supplied nine-slide outline and dark visual style, but all AI-text-detection content has been replaced. Full project title: Parameter-Efficient Fine-Tuning of a Small Language Model for Text-to-SQL Generation with QLoRA: An Empirical Study. Opening: I adapted a small pretrained coder model using QLoRA and measured which settings improve SQL generation. The contribution is an empirical pipeline and study, not a new adaptation algorithm. Suggested talk length: 8–12 minutes.')
# 2. Overview with three objective cards.
s=slide('PROJECT OVERVIEW','Main objective')
text(s,.7,2.02,11.7,1.1,'Can a small language model generate better SQL after QLoRA fine-tuning—and generalize to databases not used for adaptation?',26,WHITE,True)
for i,(verb,body) in enumerate([('Adapt','Fine-tune a frozen, quantized model with small trainable adapters.'),('Compare','Test adapter rank, placement, data size, and prompt format.'),('Generalize','Evaluate a validation-selected model on reserved databases.')]):
 x=.7+i*4.2;box(s,x,4.0,3.84,2.18);text(s,x+.2,4.2,.8,.32,f'{i+1:02d}',17,CYAN,True);text(s,x+.2,4.68,3.38,.4,verb,22,WHITE,True);text(s,x+.2,5.19,3.38,.9,body,17,TEXT)
footer(s,'Input: natural-language question + database schema. Output: one SQLite query.')
note(s,'Explain schema-conditioned text-to-SQL: the schema identifies valid tables, columns and relationships. The goal is not just executable syntax but an answer matching the question. The three aims are adaptation, controlled comparisons and generalization. Four factors are tested around a fixed reference. Public development data was reserved as local test, not an official hidden benchmark test. Generalization here is to databases excluded from fine-tuning; public pretraining exposure cannot be ruled out.')
# 3. Dataset/model section, replacing the source dataset inventory.
s=slide('DATA COLLECTION','Dataset and model')
box(s,.75,2.05,5.85,4.35);text(s,1.0,2.3,5.3,.45,'Original Spider benchmark',23,CYAN,True)
table(s,1.0,3.02,5.35,['Split','Questions','Databases'],[['Train','6,166','126'],['Validation','834','14'],['Local test','1,034','20']],[.4,.3,.3],18,.57)
text(s,1.0,5.62,5.25,.55,'Database-disjoint splits.\n6,084 full-data training examples fit the token limit.',16,TEXT)
box(s,6.85,2.05,5.7,4.35);text(s,7.12,2.3,5.12,.45,'Base model and compute',23,CYAN,True)
text(s,7.12,3.04,5.05,1.1,'Qwen2.5-Coder\n1.5B-Instruct',28,WHITE,True)
text(s,7.12,4.55,5.08,1.45,'4-bit NF4 frozen base\nGMU Hopper · Slurm batch jobs\nNVIDIA A100 · 40 GB MIG allocation',19,TEXT)
footer(s,'Spider: Yu et al. (2018). Public dev is reserved as local test. Model revision and data hashes are recorded.')
note(s,'The original Spider training split was divided by database with seed 42. The train set selects 6,166 questions across 126 databases; 82 overlength examples are discarded, retaining 6,084. Validation is 834 questions on 14 databases. Original public dev becomes the local test with 1,034 questions on 20 databases. These fine-tuning splits are database-disjoint. The pinned model revision is 2e1fd397ee46e1388853d2af2c993145b0f1098a. Experiments used PyTorch 2.6.0+cu124, Transformers 4.51.3, PEFT 0.15.2, Accelerate 1.6.0, datasets 3.5.0, bitsandbytes 0.45.5. Allocation is not measured consumption; peak PyTorch memory was about 4.8–4.9 GiB.')
# 4–7. Four pipeline-focused sections corresponding to the source's four model slides.
s=method_slide('METHODS AND EXPERIMENTS','Pretrained baseline','Measure the same model before any adapter training.',
 ['Question + schema','Chat prompt','Frozen Qwen 1.5B','Generated SQL'],
 '1. Supply the schema and a natural-language question.\n2. Generate SQL with greedy decoding; no adapter is loaded.\n3. Compare SQL text and database execution results.',
 'Establish a fair starting point.\nValidation execution:\n52.64% (439 / 834).',
 'Same quantized base and decoding settings as adapted runs. Custom exact-match and execution metrics.')
note(s,'Baseline means the exact same pretrained model and 4-bit loading configuration used without an adapter. No full retraining occurs. The plain baseline achieves validation exact match 21.82% and execution 52.64%, or 439 correct of 834. The structured baseline separately achieves 52.04% execution. Greedy decoding uses do_sample=False and at most 256 new tokens. Inherited temperature/top-p/top-k settings are ignored. SQL execution uses a read-only SQLite connection with time and row limits. Token-normalized exact match is not official Spider exact-set matching.')
s=method_slide('METHODS AND EXPERIMENTS','QLoRA and adapter rank','Train low-rank updates while keeping the quantized base weights frozen.',
 ['Frozen 4-bit base','Train Q/V adapters','Select checkpoint','Evaluate SQL'],
 '1. Train SQL completions; mask prompt and padding labels.\n2. Compare ranks 8, 16, and 32 with the other settings fixed.\n3. Select each run’s lowest-validation-loss checkpoint.',
 'Rank controls capacity.\nExecution accuracy:\n61.39% / 61.63% / 60.67%.\nHigher rank was not always better.',
 'LoRA: Hu et al. (2021). QLoRA: Dettmers et al. (2023). α/r = 2; three epochs; effective batch 16.')
note(s,'LoRA learns small matrices A and B with deltaW=(alpha/r)BA; base W0 is frozen. QLoRA additionally compresses the frozen base using NF4 and double quantization. Not all training computation or adapter weights are 4-bit. Reference Q/V rank16 has 2,179,072 trainable parameters; rank8 has half, rank32 twice that number. Validation execution correct counts are 512,514,506. Rank32 has higher normalized exact match32.85% than rank16 31.77%, but lower execution. One seed does not establish a definitive ranking or equivalence. LR0.0002, microbatch1, accumulation16, one GPU. Later epochs overfit; all supplied histories have minimum measured validation loss at epoch1.')
s=method_slide('METHODS AND EXPERIMENTS','Adapter placement','Compare Q/V adapters with adapters on attention and MLP projections.',
 ['Q, K, V, O','Gate, up, down','Rank-16 adapters','Evaluate SQL'],
 '1. Keep rank, data, prompt, and training settings fixed.\n2. Add adapters to all seven attention/MLP projections.\n3. Compare against the Q/V reference on validation.',
 'Best validation result:\n64.03% (534 / 834).\nSelected before local testing.\nMore trainable parameters, too.',
 'Capacity caveat: Q/V 2.18M versus all projections 18.46M trainable parameters (8.47×).')
note(s,'All seven projections are q_proj,k_proj,v_proj,o_proj,gate_proj,up_proj,down_proj. All-projections rank16 reaches64.03%validation execution versus61.63%Q/V,20morecorrectqueries. It also reaches35.01%exactmatch. This is not an isolated placement effect because trainable count rises2.18Mto18.46M. The all-projection training loop took about129.2minutes versus86.6minutes for Q/V; these are observed runs with possible hardware/load variation. Selection was frozen in final_runs/selection.json before local-test inference. Checkpoint reloading by lowest validation token loss is configured; only reference checkpoint state was explicitly verified in conversation, while uploaded archive lacked weights/state.')
s=method_slide('METHODS AND EXPERIMENTS','Training data and prompt format','Test how input examples and instructions affect the same reference adapter.',
 ['Nested data subsets','Three epochs each','Plain / structured','Same validation set'],
 '1. Data fractions 25% / 50% / 100% give 56.95% / 58.39% / 61.63%.\n2. Plain versus structured adapters give 61.63% versus 59.83%.\n3. Each prompt has a matching pretrained baseline.',
 'More data helped here.\nStructured wording did not.\nData size also changes the number of optimizer updates.',
 'Rank 16 · Q/V · seed 42. Fixed epochs give 285 / 570 / 1,140 steps; effects are not purely data diversity.')
note(s,'Nested subsets share the seeded training shuffle. Selected examples are1541,3083,6166; retained examples are1521,3045,6084. The 25%,50%,100%execution accuracies increase but at three fixed epochs the number of steps also rises285,570,1140. Plain pretrained52.64%vsstructured52.04%; adapted plain61.63%vsstructured59.83%. Thus adaptation improves each prompt relative to its matching baseline, but structure does not outperform plain in this run. The templates differ in both wording and formatting, so do not attribute the result only to tags. Neither input ablation uses held-out outcomes for tuning.')
# 8. Compact model comparison with editable results, replacing source screenshot/table.
s=slide('RESULTS AND COMPARISON','Comparison between configurations')
text(s,.73,1.91,11.7,.5,'Validation selects the configuration; held-out testing checks the frozen choice.',18,TEXT)
text(s,.75,2.46,11.7,.3,'VALIDATION EXECUTION ACCURACY · SAME 834 QUESTIONS',11,CYAN,True)
for i,(label,value,detail) in enumerate([('PRETRAINED','52.64%','No adapter'),('RANK 8 · Q/V','61.39%','1.09M trainable'),('RANK 16 · Q/V','61.63%','2.18M trainable'),('RANK 16 · ALL','64.03%','Selected · 18.46M')]):
 x=.75+i*3.0;box(s,x,2.95,2.85,1.4);text(s,x+.16,3.12,2.53,.27,label,12,CYAN,True);text(s,x+.16,3.51,2.53,.45,value,27,WHITE,True);text(s,x+.16,4.03,2.53,.25,detail,12,TEXT)
text(s,.75,4.63,11.7,.3,'HELD-OUT LOCAL TEST · SAME ELIGIBLE QUESTIONS FOR BOTH MODELS',11,CYAN,True)
table(s,.75,5.05,11.85,['Metric','Pretrained','Selected QLoRA','Gain'],[
 ['Execution · n=1,031','55.29%','68.87%','+13.58 pp'],['Exact match · n=1,034','26.21%','43.71%','+17.50 pp']],[.40,.20,.20,.20],19,.50)
footer(s,'Three shared reference failures excluded from execution. One seed; custom metrics, not official Spider test-suite scores.')
note(s,'The headline held-out execution comparison is570/1031=55.29%vs710/1031=68.87%,gain13.58percentagepoints. Fullset exactmatch271/1034=26.21%vs452/1034=43.71%,gain17.50points. Two references exceeded10,000rows and another timedout in one run; the union of three failures is excluded from both execution denominators. Original scores are preserved. Paired outcomes:201corrected,61regressed,509bothcorrect,260bothwrong. Gain in18of20databases. Conditional paired database-bootstrap95%interval9.53–17.97pp from10,000resamples,seed42; not training-seed uncertainty. Forty executable mismatches have AI-assisted labels with student validation pending. Reference artifacts and strict column order limit interpretation. Do not present these as official hidden-test results.')
# 9. Public demo with a new, correct QR code.
s=slide('PROJECT DEMO','Public text-to-SQL demo')
text(s,.75,1.93,7.7,.55,'Compare actual recorded predictions',25,WHITE,True)
text(s,.75,2.59,7.5,.55,'Inspect a question, its schema, and both model outputs.',18,TEXT)
for y,title,body in [(3.36,'01  RECORDED MODEL COMPARISON','Choose a saved question; compare pretrained and fine-tuned SQL.'),(4.64,'02  RESULTS AND FAILURE CASES','Explore measured scores, corrections, and remaining mistakes.')]:
 box(s,.75,y,7.4,1.06,PANEL,LINE);text(s,.97,y+.16,6.95,.3,title,16,WHITE,True);text(s,.97,y+.57,6.95,.38,body,16,TEXT)
text(s,.8,5.96,7.4,.25,'OPEN THE PUBLIC RECORDED DEMO',11,CYAN,True)
url='https://chetsp.github.io/text2sql-qlora/'
o=text(s,.8,6.29,7.6,.4,url,20,CYAN,True);o.text_frame.paragraphs[0].runs[0].hyperlink.address=url
box(s,8.77,2.16,3.74,4.42,PANEL,LINE);text(s,9.04,2.54,3.2,.5,'SCAN TO TRY IT',20,CYAN,True,PP_ALIGN.CENTER)
qr=QrCodeWidget(url);qr.qr.make();n=qr.qr.getModuleCount();quiet=4;scale=12
im=Image.new('RGB',((n+2*quiet)*scale,)*2,'white')
from PIL import ImageDraw
draw=ImageDraw.Draw(im)
for y in range(n):
 for x in range(n):
  if qr.qr.isDark(y,x):draw.rectangle(((x+quiet)*scale,(y+quiet)*scale,(x+quiet+1)*scale-1,(y+quiet+1)*scale-1),fill='black')
qrpath=OUT/'assets/text2sql-demo-qr.png';im.save(qrpath)
s.shapes.add_picture(str(qrpath),Inches(9.3),Inches(3.18),width=Inches(2.7),height=Inches(2.7));text(s,9.1,6.03,3.1,.35,'Open on your phone',15,TEXT,align=PP_ALIGN.CENTER)
text(s,.75,6.91,10.5,.24,'Source: github.com/chetsp/text2sql-qlora · Recorded outputs; no live inference or SQL execution.',10,TEXT)
note(s,'Open https://chetsp.github.io/text2sql-qlora/ or scan the QR code. This public GitHub Pages site needs no sign-in. Twelve recorded cases load automatically; these are curated for explanation and not a random performance sample. Choose the poker-player names case dev-659 to show a corrected join, then airlines-from-USA dev-195 for a regression. Expand schema and reference SQL. The site does not generate new SQL or execute queries; the editable walkthrough builds prompts and has labeled illustrative references. Attribution: Spider Yu etal2018,CCBY-SA4.0. Method sources: Dettmers etal2023QLoRA arxiv2305.14314;Hu etal2021LoRA arxiv2106.09685;Wolf etal2020Transformers aclanthology2020.emnlp-demos.6. Qwen modelcard:huggingface.co/Qwen/Qwen2.5-Coder-1.5B-Instruct. Full references,versions,limitations and AI-assisted-review status are in the report. Close by emphasizing the13.58ppheldoutgain under a bounded,single-seed protocol.')
R.core_properties.title='Text-to-SQL with QLoRA — Project Presentation';R.core_properties.author='Chetana Patel';R.core_properties.subject='Nine-slide project presentation following supplied outline';R.core_properties.keywords='QLoRA,LoRA,Spider,Text-to-SQL,GMU Hopper'
# Keep hyperlinks readable against the dark background in exported slides.
from lxml import etree
for part in R.part.package.iter_parts():
 if str(part.partname).startswith('/ppt/theme/') and str(part.partname).endswith('.xml'):
  theme=etree.fromstring(part.blob);ns={'a':'http://schemas.openxmlformats.org/drawingml/2006/main'}
  for name,color in [('hlink',CYAN),('folHlink',PURPLE)]:
   el=theme.find('.//a:clrScheme/a:'+name,ns)
   if el is not None:
    for c in list(el):el.remove(c)
    etree.SubElement(el,'{'+ns['a']+'}srgbClr').set('val',color)
  part._blob=etree.tostring(theme,xml_declaration=True,encoding='UTF-8',standalone=True)
out=OUT/'text2sql-qlora-outline.pptx';R.save(out)
check=Presentation(out);assert len(check.slides)==9
texts=[]
for i,s in enumerate(check.slides,1):
 assert s.notes_slide.notes_text_frame.text.strip()
 for sh in s.shapes:
  assert sh.left>=0 and sh.top>=0 and sh.left+sh.width<=check.slide_width+Inches(.02) and sh.top+sh.height<=check.slide_height+Inches(.02),(i,'out of bounds')
  if sh.has_text_frame:texts.append(sh.text)
joined=' '.join(texts)
for forbidden in ['Yash','Aakash','Aditya','Daniel','Streamlit','TF-IDF','165,087','CS747-AI-Text-Detection']:assert forbidden not in joined,forbidden
assert '68.87%' not in joined # These results are editable table cells, checked below.
alltable=' '.join(c.text for s in check.slides for sh in s.shapes if sh.has_table for row in sh.table.rows for c in row.cells)
assert '68.87%' in alltable and '55.29%' in alltable and '+13.58 pp' in alltable
(OUT/'outline-speaker-notes.txt').write_text('\n\n'.join(f'SLIDE {i}\n'+s.notes_slide.notes_text_frame.text for i,s in enumerate(check.slides,1)))
print('Created nine-slide outline deck; source-topic content removed, correct demo QR, speaker notes and editable tables.')
