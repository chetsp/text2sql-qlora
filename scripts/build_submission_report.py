"""Build course-format final report from recorded project evidence (no training rerun)."""
import json, csv, re
from pathlib import Path
from xml.sax.saxutils import escape
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak, Table, TableStyle, Image, KeepTogether
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from docx import Document
from docx.shared import Inches, Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
from PIL import Image as PILImage
ROOT=Path(__file__).resolve().parents[1]; OUT=ROOT/'report'; A=ROOT/'analysis/final'; OUT.mkdir(exist_ok=True)
# Reuse evidence-grounded source paragraphs, not the old draft's layout or submission claims.
old=(ROOT/'scripts/build_final_report.py').read_text(); ns={'__file__':str(ROOT/'scripts/build_final_report.py')}
exec(compile(old.split('styles=getSampleStyleSheet()')[0], '<report-content>', 'exec'),ns)
oldpages=ns['pages']; TITLE=ns['TITLE']
blocks=[]
def p(t): blocks.append(('p',t))
def h(t): blocks.append(('h',t))
def table(t): blocks.append(('table',t))
def fig(name,caption): blocks.append(('fig',(name,caption)))

# Report architecture: feedback is routed outside boxes, with explicit training/inference separation.
figp,ax=plt.subplots(figsize=(10,4.5));ax.set_xlim(0,10);ax.set_ylim(0,4.5);ax.axis('off')
def box(x,y,w,hh,label,color):
    ax.add_patch(FancyBboxPatch((x,y),w,hh,boxstyle='round,pad=0.035',edgecolor=color,facecolor='#f4f7fb',linewidth=1.5))
    ax.text(x+w/2,y+hh/2,label,ha='center',va='center',fontsize=11,color='#15354b',linespacing=1.25)
def arrow(a,b,color='#274c70'):
    ax.annotate('',xy=b,xytext=a,arrowprops=dict(arrowstyle='->',color=color,lw=1.7,shrinkA=0,shrinkB=0))
purple='#7040a0';green='#18765e'
ax.text(.12,4.13,'TRAINING  |  Learn the adapter weights',fontsize=12,fontweight='bold',color=purple)
training=[('Question + schema\n+ reference SQL'),('Chat template\nTokenization\nPrompt labels: -100'),('Frozen 4-bit Qwen\n+ trainable LoRA\nA/B matrices'),('SQL-token loss\nBackpropagation\nOptimizer update')]
for x,label in zip([.12,2.62,5.12,7.62],training):box(x,2.82,2.2,.92,label,purple)
for x in [2.32,4.82,7.32]:arrow((x,3.28),(x+.30,3.28),purple)
# U-shaped feedback path entirely below the boxes; no connector crosses a label.
ax.plot([8.72,8.72,6.22],[2.785,2.38,2.38],color=purple,lw=1.7)
arrow((6.22,2.38),(6.22,2.785),purple)
ax.text(7.47,2.10,'Update A/B only; keep base frozen',ha='center',fontsize=10.5,color=purple)
ax.text(.12,1.74,'INFERENCE + EVALUATION  |  No weight updates',fontsize=12,fontweight='bold',color=green)
inference=['New question\n+ schema\nFormat and tokenize','Same frozen Qwen\n+ saved trained\nadapter weights','Generate SQL\nGreedy decoding\nUp to 256 new tokens','Offline evaluator\nCompare SQL text\nand SQLite results']
for x,label in zip([.12,2.62,5.12,7.62],inference):box(x,.36,2.2,1.02,label,green)
for x in [2.32,4.82,7.32]:arrow((x,.87),(x+.30,.87),green)
# Use explicit page bounds; vector copies preserve legibility when zoomed.
figp.subplots_adjust(left=.01,right=.99,bottom=.02,top=.99)
arch=OUT/'final-report-architecture.png'
for ext in ['png','pdf','svg']:figp.savefig(OUT/f'final-report-architecture.{ext}',dpi=300,facecolor='white')
plt.close(figp)

h('1. Introduction and research questions')
p('Natural-language interfaces can make relational data more accessible, but translating a question into SQL requires more than producing syntactically valid code. A system must ground names in an unfamiliar schema, select the intended population, compose joins and aggregation, and preserve details such as duplicates and ordering. Small open models offer an attractive deployment footprint, yet their out-of-the-box SQL accuracy may be insufficient. Full fine-tuning also requires gradients and optimizer state for the base weights, increasing training memory requirements.')
p('This project investigates whether QLoRA can adapt a small pretrained coder model for cross-domain text-to-SQL. LoRA expresses each trainable weight adjustment through low-rank matrices [2]; QLoRA combines adapters with a quantized frozen base [1]. The contribution is an empirical implementation and analysis pipeline, not a new architecture or optimization algorithm. Established libraries implement the transformer, quantization and adapter primitives; project-specific code controls schema preparation, prompts, experiments, bounded SQL evaluation and result analysis.')
p('The study asks five questions: (1) Does fine-tuning improve the same model relative to its no-adapter baseline? (2) How does adapter rank affect accuracy? (3) How does adapting attention and feed-forward projections compare with query/value projections alone? (4) How does training-data fraction affect accuracy under a fixed-epoch schedule? (5) Does a structured prompt outperform a plain instruction? A final question concerns the remaining errors and the reliability of the evaluation itself.')
p('The original proposal is fulfilled through rank, placement, data-fraction and prompt comparisons, followed by reserved local-test evaluation and qualitative analysis. The optional 7B comparison was not performed. The optional demonstration was implemented as an accessible recorded-output website rather than a live model service. This distinction avoids implying that arbitrary questions entered in the browser receive fresh predictions.')
p('Related work provides both the adaptation methods and the benchmark. Spider evaluates schema-conditioned SQL across databases [3]. Transformers and PEFT supply reusable model and adaptation infrastructure [4,5]. Work on distilled test suites motivates caution when treating agreement on a single database as semantic equivalence [7]. This project uses a custom local evaluator and does not claim to reproduce official Spider exact-set or test-suite scores.')

h('2. Dataset and preprocessing')
p(oldpages[1][1][1].replace('The training/validation source files were not supplied in the archive, so their stored checksums and database-disjoint construction were not independently regenerated here; the local-test file checksum was verified.','The pipeline records source and split checksums in manifest.json. Later analysis verified the supplied local-test checksum and used recorded metadata for the training/validation split.'))
table([['Split','Questions','Databases','Role'],['Training','6,166','126','Adapter fitting'],['Validation','834','14','Checkpoint/configuration selection'],['Reserved local test','1,034','20','Final evaluation after selection']])
p('Each prepared record stores an ID, question, reference SQL, database ID, relative SQLite path and serialized schema. spider_schema() produces CREATE TABLE statements with original table/column names, types and primary keys, followed by foreign-key comments. Database contents are not embedded in the prompt. prepare_spider() uses grouped_split(seed=42) and writes JSONL files; schema and question fields are therefore reproducible inputs to generation. The reserve is Spider public development data, not an official hidden test set. Database disjointness prevents overlap in this fine-tuning split but does not rule out exposure during base-model pretraining.')
p('Training subsets are created by the same seeded shuffle and prefix selection, giving nested 25%, 50% and full-data samples. encode_example() tokenizes the entire prompt plus reference completion and EOS. If the result exceeds 2,048 tokens, the entire example is discarded rather than truncating away part of the target SQL. Full-data training retains 6,084 of 6,166 examples; the 25% subset retains 1,521 of 1,541 and the 50% subset retains 3,045 of 3,083. All 834 validation examples fit the training-length limit.')
p('The code also includes an optional sql-create-context preparation path that deduplicates records and groups by exact schema hash. That path has no supplied executable database and therefore supports exact-match evaluation only. It was a development option and is not the source of the reported Spider results. Related-but-nonidentical schemas can overlap semantically under exact-schema grouping, so its split protocol should not be equated with Spider database-disjoint evaluation.')

h('3. Model, prompting and parameter-efficient training')
p('The base model is Qwen/Qwen2.5-Coder-1.5B-Instruct [6], pinned in recorded Hopper runs to revision 2e1fd397ee46e1388853d2af2c993145b0f1098a. load_model() calls AutoModelForCausalLM.from_pretrained() with BitsAndBytesConfig(load_in_4bit=True, bnb_4bit_quant_type="nf4", bnb_4bit_use_double_quant=True). Computation uses bfloat16 when the GPU supports it and float16 otherwise. Quantization reduces storage for the frozen base; it does not mean that all tensors or arithmetic operate in four bits.')
fig(str(arch),'Figure 1. Training and inference architecture. Reference SQL participates in supervised training targets; inference receives only the question and schema. The feedback path changes LoRA weights, not the frozen base.')
p('The pretrained decoder contains 28 transformer blocks. Attention uses query, key, value and output projections; the gated feed-forward network uses gate, up and down projections. The selected adapter configuration targets all seven projection types in every block. For an adapted linear transformation, y = W0 x + (alpha/r) B A D(x), where W0 is frozen, A has shape r by input dimension, B has shape output dimension by r, and D denotes adapter dropout during training. Rank r controls adapter capacity. For r=16, alpha=32 and dropout=0.05, the adapter scale is 2. PEFT attaches these updates without replacing the original base weights.')
p('The reference comparison targets q_proj and v_proj only and has 2,179,072 trainable parameters at rank 16. The selected model additionally targets k_proj, o_proj, gate_proj, up_proj and down_proj, yielding 18,464,768 trainable parameters, approximately 1.2% of the base model scale and 8.47 times the Q/V adapter count. Both placements keep the original base frozen. Placement and trainable capacity therefore change together; their effects cannot be separated from this comparison alone.')
p('core.prompt() combines an instruction, schema and question. The selected plain instruction is “Write one SQLite SELECT query. Return SQL only.” The structured alternative adds SQLite-expert wording and schema/question tags. messages() wraps one user message, and render() applies the pretrained tokenizer chat template with an assistant-generation prefix. The structured experiment changes wording and formatting together, not just XML-style tags.')
p('Training uses teacher forcing: the correct SQL follows the prompt, and the model predicts each next completion token from preceding tokens. The objective is L = -(1/N) sum over unmasked target positions of log p_theta(s_t | prompt, s_<t). Transformers performs the causal shift internally. Prompt and padding labels are -100, excluding them from the loss while retaining prompt tokens as attention context. SQL and EOS tokens contribute. This is next-token cross-entropy, not execution-based reinforcement learning.')
table([['Setting','Value / behavior'],['Selected rank / alpha / dropout','16 / 32 / 0.05; no adapter bias'],['Optimizer / initial learning rate','Paged 8-bit AdamW / 0.0002'],['Schedule / epochs','Linear decay; no warmup configured / 3 epochs'],['Microbatch / accumulation','1 / 16; effective batch 16 on one GPU'],['Length / random seed','2,048 training tokens / 42'],['Checkpoint selection','Lowest validation loss; evaluate/save each epoch'],['Generation','Greedy; maximum 256 new tokens']])
p('prepare_model_for_kbit_training() freezes the base and enables gradient checkpointing; get_peft_model() adds LoRA A/B matrices. Trainer.train() manages forward computation, loss, backpropagation and optimizer updates. Gradients accumulate across 16 microbatches before an update; partial groups can differ. Non-reentrant gradient checkpointing saves activation memory by recomputing values. Training disables the model cache. Tokenizer padding is right-sided for training and left-sided for inference; with microbatch one and dynamic padding, training normally needs no padding positions.')
p('Validation and checkpoint saving occur after each epoch, with load_best_model_at_end=True, metric_for_best_model="eval_loss", greater_is_better=False and save_total_limit=2. All three epochs run; selecting the lowest-loss checkpoint is not early stopping. Trainer saves the chosen adapter and tokenizer, while project code records configuration, dataset hashes, token counts, training time, trainable parameter count, GPU name, peak PyTorch-allocated memory, training history and a pip environment listing.')

h('4. Experimental and evaluation protocol')
p('Experiments ran as Slurm batch jobs on George Mason University’s Hopper cluster, using one NVIDIA A100 3g.40gb MIG allocation, four CPU cores and 32 GB host memory. The reported software stack was PyTorch 2.6.0+cu124, Transformers 4.51.3, PEFT 0.15.2, Accelerate 1.6.0, datasets 3.5.0 and bitsandbytes 0.45.5 [4,5,8]. TRL was not used in these recorded runs. The Q/V rank-16 training run took approximately 86.6 minutes; the selected all-projection run took 129.2 minutes. Recorded peak PyTorch-allocated GPU memory was 4.77 and 4.90 GiB respectively; these figures exclude some GPU overhead and do not describe the entire 40 GB allocation as consumed memory.')
p('predict() loads the same quantized base with either no adapter or PeftModel.from_pretrained(..., adapter). model.eval() and torch.inference_mode() prevent training behavior and gradient recording. Greedy model.generate(do_sample=False, max_new_tokens=256) produces tokens autoregressively until EOS or the limit. Only the newly generated portion is decoded. The code checks prompt length plus generation budget against model context capacity. No retrieval, external query repair, or execution-guided decoding is added.')
p('All nine validation runs contain the same 834 question IDs and file hash, with zero reference execution errors. Baselines match the prompt and quantization settings used by their corresponding adapter experiments. Rank comparisons use 8, 16 and 32 on Q/V projections; placement compares Q/V versus all seven at rank 16; data-size and prompt comparisons use rank-16 Q/V adapters. The final all-seven plain/full-data configuration was selected by highest observed validation execution accuracy. Its selection record and configurations were frozen before reserved-test inference.')
p('The CLI evaluate command enforces identical data/prediction ID sets with no duplicates. score() extracts a whole fenced SQL block if present and computes normalized exact match. normalize_sql() lowercases unquoted tokens, preserves quoted strings and identifiers, and removes trailing semicolons. Exact match is the fraction of matching normalized token tuples, not official Spider structural matching. It can reject different SQL formulations that correctly answer the same question.')
p('For execution comparison, execute() runs the reference and prediction against the same SQLite database using a read-only connection, query-only mode and an authorizer blocking writes and dangerous file/extension functions. A VM progress handler enforces a two-second deadline and result materialization is capped at 10,000 rows. If the reference has an outermost ORDER BY, ordered result lists are compared; otherwise Counter comparisons preserve duplicate multiplicities. Column positions remain strict and floating-point tolerance is not implemented. A failed prediction is incorrect; a failed reference is unscorable, not an automatic model error.')
p('Execution accuracy is the number of result-matching predictions divided by scorable questions. Reference failures initially produced unequal test denominators. To make the final comparison fair, the union of three reference-failure IDs was excluded from both models: dev-455 and dev-456 exceeded the row cap; dev-459 timed out in the selected evaluation. This leaves the same 1,031 execution questions. Exact match still uses all 1,034. The original metrics and scores remain preserved; the shared-subset correction changes scoring eligibility, not models or predictions.')

h('5. Validation results and ablations')
table(oldpages[2][2][1])
fig('validation_comparison.png','Figure 2. Completed validation experiments on the same 834 questions. Small differences between adapter configurations are descriptive single-seed results, not established significance claims.')
p(oldpages[2][4][1])
p('Adapter placement on all seven projections reaches 64.03% execution accuracy, versus 61.63% for Q/V rank 16, a gain of 2.40 percentage points or 20 correct validation answers. This is the highest observed validation execution score and determined the final configuration. The gain accompanies an 8.47-fold increase in trainable adapter parameters; a matched-parameter placement experiment would be needed to isolate the location effect.')
p('Data fractions of 25%, 50% and 100% yield execution accuracies of 56.95%, 58.39% and 61.63%. This supports a beneficial trend under the chosen training schedule, but fixed epochs also produce 285, 570 and 1,140 optimizer steps. Increased data diversity and increased update budget are confounded. The experiment does not establish how the fractions would compare at matched compute or matched optimization steps.')
p('Structured-prompt fine-tuning reaches 59.83%, improving over its matching 52.04% pretrained baseline but trailing the plain adapter by 1.80 points. Plain and structured pretrained baselines themselves differ (52.64% versus 52.04%). Thus the evidence supports using the plain template for this study, not a general rule that structured prompts are worse. No additional rank or prompt selection was performed using reserved-test results.')

h('6. Reserved local-test results')
p('The held-out comparison tests whether the validation-selected improvement extends to database schemas outside fine-tuning and validation. Both prediction files cover all 1,034 reserved question IDs and have the same verified data hash. Table 4 reports the shared-denominator execution comparison alongside exact match, whose denominator remains unchanged.')
table(oldpages[3][3][1])
fig('heldout_comparison.png','Figure 3. Pretrained versus validation-selected QLoRA on the reserved local test. Execution uses a shared 1,031-question subset; exact match uses all 1,034 questions.')
p(oldpages[3][5][1])
p(oldpages[3][6][1])
p('The exact-match increase is 17.50 percentage points, from 271 to 452 matching queries. The execution gain is 13.58 percentage points, not a 13.58% relative increase. Baseline execution was initially reported as 570/1,032; the common comparison uses 570/1,031. The selected count remains 710/1,031. Reporting the shared denominator avoids attributing a reference timeout to model behavior.')
p('These results support the primary project goal: the same small model improves substantially after adapter training on this protocol. They do not establish parity with larger language models, commercial text-to-SQL products, or published official Spider scores, because those systems were not evaluated under this experiment. Neither public-dev reservation nor database disjointness proves absence of base-model pretraining exposure.')

h('7. Error analysis and qualitative examples')
p(oldpages[4][1][1])
table(oldpages[4][2][1])
p('For a concrete correction, dev-659 asks “What are the names of poker players?” The baseline predicts SELECT Name FROM people, which returns all people. The adapter predicts SELECT T2.Name FROM poker_player AS T1 JOIN people AS T2 ON T1.People_ID = T2.People_ID, restricting results to the intended population. The reference uses the same join relation with different aliases. The saved execution labels mark the baseline incorrect and the adapter correct. This illustrates schema-conditioned selection and joining, but is an explanatory example rather than a randomly sampled estimate of join improvements.')
p('Conversely, dev-866 illustrates a regression: adding DISTINCT to a request for grades removes repeated rows, causing disagreement with the reference multiset. dev-195 counts airports when the question asks for USA airlines. These failures show that valid SQL can still answer the wrong question. Corrected and regressed cases should both appear in a demonstration; displaying only successful corrections would hide an important limitation.')
p(oldpages[4][4][1].replace('AI-assisted SQL inspection has now annotated all 40 seed-42 sampled cases', 'AI-assisted SQL inspection provisionally annotated all 40 seed-42 sampled cases').replace('Targeted Hopper outputs now cover', 'Targeted Hopper outputs cover'))
p('Error-annotation procedures were AI-assisted. They are not presented as independently human-validated judgments or as an official relabeling of Spider. Student validation remains pending. Sample frequencies describe the 40 inspected executable mismatches, not all failures or all test questions. Potential reference issues can coexist with definite model defects, and output agreement after a column permutation does not establish equivalence on every possible database. Original accuracy values were not changed in response to qualitative findings.')

h('8. Learning behavior and limitations')
fig('validation_learning_curves.png','Figure 4. Validation token loss by epoch. All supplied histories have their lowest measured loss at epoch 1; subsequent decreases in training loss do not imply improved generalization.')
p(oldpages[5][2][1])
p(oldpages[5][3][1])
p('A single training seed limits confidence in small configuration differences. The database-cluster bootstrap reflects sampling uncertainty for the fixed models, not variability across independent training runs. Adapter placement changes capacity, data fractions change update count, and prompt templates change wording and formatting. These confounds are explicitly retained in the interpretation rather than treated as isolated causal effects.')
p('The evaluator has several limitations: result equality on one database can be coincidental, correct queries can differ in output-column order, floating-point comparisons are strict, and deadlines can change reference eligibility between runs. The shared-subset protocol repairs comparability for observed failures but does not replace a stable official test-suite evaluation. Future work should use official evaluation tooling and multiple database instances where available [7].')
p('Run logs included compatibility and environment warnings. Training and validation progressed, and recorded jobs completed; warnings are not evidence by themselves that outputs are invalid. Inspection of the pinned model configuration shows use_sliding_window=false, although an SDPA-related warning was emitted. This is not a backend-equivalence test. The loss-label warning also does not override the explicitly supplied label tensors and observed validation loss. Sampling-parameter warnings arise from inherited settings under greedy decoding and do not justify changing the completed evaluation protocol.')
p('The final analysis was reconstructed from saved predictions, scores, metadata and histories, rather than rerunning all training and SQL evaluation. The supplied result archive lacks adapter weights, checkpoint state, training/validation JSONL and per-run environment files. Targeted Hopper diagnostics supplement that archive but are not full benchmark re-execution. The source requests best-checkpoint reload, and Q/V checkpoint-381 was explicitly inspected during the project; the selected adapter weight identity cannot be independently confirmed from the analysis archive alone. Original weights, state and environments should therefore accompany an archival submission where feasible.')

h('9. Reproducibility, demonstration and conclusion')
p('The repository separates dataset preparation (data.py), prompt and SQL evaluation utilities (core.py), quantized model loading/training/generation (model.py), CLI orchestration (cli.py) and experiment analysis. The command sequence is prepare -> train -> predict -> evaluate -> analyze. Configurations record rank, targets, training fraction, prompt, length, seed and generation budget. Data manifests and prediction metadata contain SHA-256 hashes. analysis/final retains validation tables, paired outcomes, per-database results, figures, annotated cases, diagnostic evidence and preserved source metrics.')
p('Transformers supplies Qwen and Trainer, PEFT supplies LoRA, bitsandbytes supplies quantization and the paged optimizer, and PyTorch supplies tensor operations/autograd. The project implements the surrounding experimental pipeline and evaluator. The base-model repository declares Apache-2.0; dataset-derived excerpts retain Spider attribution and the applicable CC BY-SA 4.0 notices. Libraries and data sources are cited in the references. No claim is made that QLoRA, LoRA, Qwen or Spider was created by this project.')
p('The public demo at https://chetsp.github.io/text2sql-qlora/ is a static GitHub Pages site. It displays 12 curated saved comparisons: four corrections, three regressions, three shared failures and two shared successes. Visitors can inspect questions, schemas, reference SQL, both model outputs and saved execution labels. Examples are curated rather than a random accuracy sample. The alternate editable walkthrough builds prompts and displays hand-authored illustrations; importing JSON displays additional recorded outputs. Neither mode performs live model inference or SQL execution. A future live service would require a separately hosted model backend.')
p('In conclusion, QLoRA achieved the project’s primary objective: adapting a small frozen coder model improved schema-conditioned SQL generation. The validation-selected all-seven rank-16 model increased held-out execution accuracy from 55.29% to 68.87%, with 140 additional correct answers on the common subset, while full-set normalized exact match increased from 26.21% to 43.71%. Rank was not monotonically beneficial, larger data/update budgets helped, structured prompts were not automatically better, and later epochs overfit according to validation loss.')
p('Likely explanations include task-specific supervision and greater adaptation flexibility across attention and feed-forward processing. The reduction in schema errors is consistent with improved schema use, but the experiment does not prove the internal mechanism or isolate placement from capacity. Remaining semantic errors, regressions and reference artifacts demonstrate why execution checks and qualitative inspection are complementary. The most useful extensions are repeated seeds, matched-capacity placement, matched-update data comparisons, official test-suite evaluation and independent validation of the sampled annotations. The optional larger-model comparison remains future work.')
p('Individual contribution: Chetana Patel conducted this solo project, integrating the training/evaluation pipeline, running experiments on GMU Hopper, examining results, and preparing the demonstration and report. Established open-source implementations supply the model and adaptation algorithms. AI tools assisted code/document preparation and provisional error interpretation; those annotations are explicitly identified as awaiting independent student validation.')

refs=[v for k,v in oldpages[6] if k=='ref']
refs[4]='[5] Hugging Face PEFT, Accelerate and datasets; bitsandbytes. https://github.com/huggingface/peft ; https://github.com/huggingface/accelerate ; https://github.com/huggingface/datasets ; https://github.com/bitsandbytes-foundation/bitsandbytes . Versions used: PEFT 0.15.2, Accelerate 1.6.0, datasets 3.5.0 and bitsandbytes 0.45.5.'
refs.extend(['[8] PyTorch. Tensor computation, autograd and neural-network library. https://pytorch.org/ ; source: https://github.com/pytorch/pytorch . Version used: 2.6.0+cu124.', '[9] Hugging Face Transformers source. https://github.com/huggingface/transformers . Version used: 4.51.3.', '[10] SQLite. Database engine and SQL documentation. https://www.sqlite.org/ ; Python sqlite3 interface: https://docs.python.org/3/library/sqlite3.html .', '[11] Patel, C. Project source, configurations and analysis artifacts. https://github.com/chetsp/text2sql-qlora . Recorded demonstration: https://chetsp.github.io/text2sql-qlora/ .', '[12] George Mason University Office of Research Computing. Hopper cluster. https://orc.gmu.edu/ .', '[13] Spider dataset attribution and license notice. https://yale-lily.github.io/spider ; Creative Commons Attribution-ShareAlike 4.0: https://creativecommons.org/licenses/by-sa/4.0/ .'])

styles={}
for key,font,size,lead in [('p','Times-Roman',11,12.7),('h','Times-Bold',13,15),('caption','Times-Roman',11,12.3),('title','Times-Bold',19,22),('sub','Times-Roman',12,15)]:
    styles[key]=ParagraphStyle(key,fontName=font,fontSize=size,leading=lead,spaceAfter=8,alignment=TA_CENTER if key in ('title','sub') else 0,splitLongWords=True)
pdf=[]; doc=Document();s=doc.sections[0];s.top_margin=s.bottom_margin=s.left_margin=s.right_margin=Inches(1)
s.page_width=Inches(8.5);s.page_height=Inches(11)
n=doc.styles['Normal'];n.font.name='Times New Roman';n.font.size=Pt(11);n.paragraph_format.line_spacing=1;n.paragraph_format.space_after=Pt(7)
for sn in ['Heading 1','Title']:doc.styles[sn].font.name='Times New Roman'
doc.styles['Heading 1'].font.size=Pt(13);doc.styles['Title'].font.size=Pt(19)
doc.core_properties.title=TITLE;doc.core_properties.author='Chetana Patel'
f=s.footer.paragraphs[0];f.alignment=WD_ALIGN_PARAGRAPH.RIGHT;f.add_run('Chetana Patel | ');field=OxmlElement('w:fldSimple');field.set(qn('w:instr'),'PAGE');f._p.append(field)

def text(t,kind='p'):
    pdf.append(Paragraph(escape(t).replace('\n','<br/>'),styles[kind]))
    dp=doc.add_paragraph(t,'Heading 1' if kind=='h' else 'Title' if kind=='title' else None)
    if kind in ['title','sub']:dp.alignment=WD_ALIGN_PARAGRAPH.CENTER

def image(path,caption,maxh=210):
    path=Path(path); iw,ih=PILImage.open(path).size; w=min(468,maxh*iw/ih);hh=w*ih/iw
    pdf.append(KeepTogether([Image(str(path),width=w,height=hh),Spacer(1,5),Paragraph(escape(caption),styles['caption'])]))
    dp=doc.add_paragraph();dp.alignment=WD_ALIGN_PARAGRAPH.CENTER;dp.add_run().add_picture(str(path),width=Inches(w/72));doc.add_paragraph(caption)

text(TITLE,'title');text('Chetana Patel\nSolo project | CS 747: Deep Learning\nGeorge Mason University | Fall 2026\nFinal Project Report | December 2026','sub')
text('Executive summary','h')
text('This project studies QLoRA fine-tuning of Qwen2.5-Coder-1.5B-Instruct for cross-domain text-to-SQL. A custom pipeline prepares database-disjoint Spider splits and trains SQL-completion adapters over a frozen 4-bit NF4 base. Experiments compare adapter rank, placement, training-data fraction and prompt format. Rank-16 adapters on all seven attention and MLP projections achieve the highest observed validation execution accuracy, 64.03%. After configuration selection, reserved local-test execution accuracy rises from 55.29% to 68.87% on the same 1,031 scorable questions, a 13.58 percentage-point gain. Normalized exact match on all 1,034 questions rises from 26.21% to 43.71%. Larger rank does not consistently help, and validation loss worsens after the first epoch. Results are limited by a single seed, custom metrics, capacity/update-budget confounds and reference execution limits. Error interpretation is AI-assisted and awaits independent student validation.')
image(arch,'System overview: adapter-only training, followed by frozen-weight SQL generation and separate evaluation.',maxh=175)
pdf.append(PageBreak());doc.add_page_break()
for kind,val in blocks:
    if kind in ['p','h']:text(val,kind)
    elif kind=='fig':
        name,cap=val;image(Path(name) if Path(name).is_absolute() else A/'figures'/name,cap,maxh=220)
    elif kind=='table':
        count=len(val[0]); widths=([115,353] if count==2 else [170,149,149] if count==3 else [219,83,83,83])
        cells=[[Paragraph(escape(str(v)),styles['p']) for v in row] for row in val]
        t=Table(cells,colWidths=widths,repeatRows=1,hAlign='LEFT');t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#E8EFF5')),('VALIGN',(0,0),(-1,-1),'TOP'),('LEFTPADDING',(0,0),(-1,-1),5),('RIGHTPADDING',(0,0),(-1,-1),5),('BOTTOMPADDING',(0,0),(-1,-1),4),('LINEBELOW',(0,0),(-1,0),.5,colors.HexColor('#73859a'))]));pdf.extend([t,Spacer(1,9)])
        dt=doc.add_table(rows=0,cols=count);dt.style='Light Shading Accent 1'
        for row in val:
            for cell,v in zip(dt.add_row().cells,row):
                cell.text=str(v)
                for pp in cell.paragraphs:
                    for r in pp.runs:r.font.size=Pt(11)
        doc.add_paragraph()
pdf.append(PageBreak());doc.add_page_break();text('References','h')
for r in refs:text(r)

def footer(c,d):
    c.setFont('Times-Roman',9);c.drawString(72,39,'Chetana Patel | CS 747 | Text-to-SQL with QLoRA');c.drawRightString(540,39,str(d.page))
SimpleDocTemplate(str(OUT/'final-report.pdf'),pagesize=(612,792),leftMargin=72,rightMargin=72,topMargin=72,bottomMargin=72,title=TITLE,author='Chetana Patel').build(pdf,onFirstPage=footer,onLaterPages=footer)
doc.save(OUT/'final-report.docx')
(OUT/'final-report-content.json').write_text(json.dumps({'title':TITLE,'blocks':blocks,'references':refs},indent=2))
print('Built report/final-report.pdf and .docx (11-point body, one-inch margins).')
