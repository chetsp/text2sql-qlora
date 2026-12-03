"""Editable 13-slide talk + 12 backup slides with examples, notes and Q&A."""
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
prefix=(ROOT/'scripts/build_academic_outline_presentation.py').read_text().split('# 1. Title')[0].replace("f'{len(R.slides)}/14'","f'{len(R.slides)}'")
exec(compile(prefix,'<slide-helpers>','exec'))
from docx import Document
from docx.shared import Pt as DPt, Inches as DInches
GUIDE=[]
def notes(s,script,qa='',timing='Backup'):
    n=f'TIMING: {timing}\n\nSPEAKING SCRIPT\n{script}\n\nQUESTIONS AND ANSWERS\n{qa}'
    note(s,n);GUIDE.append((len(R.slides),s.shapes[2].text if len(s.shapes)>2 and s.shapes[2].has_text_frame else 'Title',n))
def tag(s,label='BACKUP · USE FOR QUESTIONS'):
    text(s,.65,1.23,12,.32,label,12,PURPLE,True)
def callout(s,value,y=5.65,color='E8F2F8'):
    rect(s,.65,y,12,.82,color);text(s,.87,y+.14,11.55,.57,value,20,NAVY,True)
def code(s,x,y,w,h,value,size=18):
    rect(s,x,y,w,h,'F0F4F8',LINE)
    o=text(s,x+.18,y+.16,w-.36,h-.25,value,size,NAVY)
    for p in o.text_frame.paragraphs:p.font.name='Consolas';p.space_after=Pt(3)
    return o
# 1
s=slide('Text-to-SQL with QLoRA')
text(s,.75,1.7,11.8,1.5,'Can small adapters make a small\nlanguage model better at SQL?',33,NAVY,True)
text(s,.8,3.7,11.6,.65,'Chetana Patel · Solo project · GMU · CS 747',23,GRAY)
callout(s,'Held-out execution accuracy: 55.29% → 68.87%',5.15)
foot(s,'Full project title: Parameter-Efficient Fine-Tuning of a Small Language Model for Text-to-SQL Generation with QLoRA: An Empirical Study.')
notes(s,'Hello, I am Chetana Patel. This project studies whether QLoRA can improve a small model at generating SQL while leaving its original weights frozen. I built the experiment and evaluation pipeline, ran the experiments on GMU Hopper, and analyzed improvements and failures. The final model increased held-out execution accuracy from 55.29 to 68.87 percent.','Q: Is QLoRA your invention? A: No. The contribution is the task-specific pipeline and empirical study using established methods.', '0:00–0:20')
#2
s=slide('1. What problem does the project solve?')
text(s,.7,1.5,12,.65,'Input: a question + schema. Output: a SQLite query.',25,NAVY,True)
code(s,.75,2.4,5.6,2.4,'Question:\nHow many students are in\neach department?\n\nSchema:\nstudents(id, name, department)',19)
code(s,6.9,2.4,5.6,2.4,'SELECT department, COUNT(*)\nFROM students\nGROUP BY department;',21)
arrow(s,6.4,3.55,6.85,3.55)
callout(s,'Valid SQL can still answer the wrong question.')
foot(s,'Illustrative example, not a measured model prediction.')
notes(s,'Text-to-SQL converts a natural-language request into a database query. Here, the user asks how many students are in each department. The schema tells the model which columns exist. The model needs to select the department, count rows and group by department. The difficult part is not just generating valid syntax: it must choose the right population, joins, filters and aggregation. My goal was to improve the same small model through task-specific training and evaluate the improvement fairly.','Q: Does the model receive table contents? A: The reported pipeline supplies the schema, not database rows. Q: Is this SQL from the experiment? A: This student example is illustrative.', '0:20–1:00')
#3
s=slide('2. Data: learn, choose, then test')
table(s,.75,1.7,11.8,['Split','Questions','Databases','Purpose'],[['Train','6,166','126','Learn adapter weights'],['Validation','834','14','Choose checkpoint/settings'],['Reserved local test','1,034','20','Evaluate frozen selection']],[.23,.16,.17,.44],20,.74)
text(s,.8,5.05,11.7,1.0,'Database sets are disjoint. Full-data training keeps 6,084 examples\nafter excluding 82 examples longer than 2,048 tokens.',22)
foot(s,'Original Spider. Public development data is reserved as our local test; it is not the official hidden test.')
notes(s,'I used Spider, which provides questions, SQL references, schemas and SQLite databases. I prepared 6,166 training questions, 834 validation questions and 1,034 reserved local-test questions. The database sets are separate, so the final set has schemas outside my fine-tuning data. Validation was used to choose settings; the reserved test was evaluated afterward. Training excluded complete examples over 2,048 tokens, leaving 6,084 usable examples. The reserved set is Spider public development data, not an official hidden test.','Q: What does held out mean? A: Kept aside from training and model selection. Q: Could Qwen have seen Spider before? A: Public-data exposure during pretraining cannot be ruled out.', '1:00–1:45')
#4
s=slide('3. Why Qwen + QLoRA?')
block(s,.75,1.75,5.6,2.5,'Frozen base','Qwen2.5-Coder-1.5B-Instruct\nCoding knowledge + instruction following\n4-bit NF4 storage saves memory',ts=24,bs=21)
block(s,6.9,1.75,5.6,2.5,'Trainable addition','LoRA adapters contain A and B matrices\nThey learn task-specific adjustments\nOriginal weights stay unchanged',ts=24,bs=21)
callout(s,'Selected model: ~1.5B frozen base + 18.46M trained adapter parameters')
foot(s,'NF4 = NormalFloat 4-bit; computation uses higher precision. No claim of superiority over other model families.')
notes(s,'Qwen Coder was a suitable starting point because it already had coding capabilities, while the 1.5-billion-parameter size made repeated single-GPU experiments practical. QLoRA stores the frozen base in 4-bit NF4 and trains small LoRA adapters. A and B form a low-rank adjustment added to the original transformation. The final configuration trained 18.46 million adapter parameters, roughly 1.2 percent of the base model scale. This does not replace Qwen: the base and adapters work together.','Q: Are all computations 4-bit? A: No. The base is quantized for storage; computation and some tensors use higher precision. Q: Did you compare quantization types? A: No.', '1:45–2:30')
#5
s=slide('4. Architecture: training versus inference')
text(s,.75,1.4,11.8,.45,'TRAINING · reference SQL supplies targets; only adapters update',20,PURPLE,True)
for x,title,body in [( .75,'Question + schema','Append reference SQL'),(3.85,'Chat template + tokens','Prompt labels = −100'),(6.95,'Frozen Qwen + LoRA','Predict next SQL tokens'),(10.05,'Loss + optimizer','Update A/B only')]:
    block(s,x,2.05,2.55,1.42,title,body,ts=17,bs=15)
for x in [3.3,6.4,9.5]:arrow(s,x,2.75,x+.5,2.75,PURPLE)
arrow(s,11.3,3.53,11.3,3.92,PURPLE);arrow(s,11.3,3.92,8.2,3.92,PURPLE);arrow(s,8.2,3.92,8.2,3.53,PURPLE)
text(s,8.3,3.98,3.9,.35,'Gradient feedback → adapters',12,PURPLE)
text(s,.75,4.43,11.8,.4,'INFERENCE + EVALUATION · no weight updates',20,GREEN,True)
for x,title,body in [(.75,'New question + schema','No reference completion'),(3.85,'Base + saved adapters','Greedy next-token generation'),(6.95,'Generated SQL','At most 256 new tokens'),(10.05,'Offline evaluator','Text + SQLite results')]:block(s,x,5.04,2.55,1.4,title,body,ts=17,bs=15)
for x in [3.3,6.4,9.5]:arrow(s,x,5.72,x+.5,5.72,GREEN)
foot(s,'Training uses teacher forcing; generation uses its own previous outputs. SQL execution is evaluation, not the training loss.')
notes(s,'This diagram shows the two paths. During training, the question and schema are formatted with the model chat template, and correct SQL is appended. The tokenizer converts text into tokens. Qwen processes the sequence with its original weights frozen and its adapters trainable. Cross-entropy measures SQL-token prediction errors. Backpropagation calculates gradients, and the optimizer updates A and B. Prompt labels are masked from loss, but the prompt remains available as attention context. During inference, I load the saved adapters with the same base. The question and schema are supplied without reference SQL. Greedy decoding chooses the highest-probability next token repeatedly, stopping at the end token or 256 new tokens. The separate evaluator then checks the output.','Q: Does inference learn? A: No, weights remain fixed. Q: Is a token a whole word? A: It may be a word, part of a word or punctuation. Q: Is reference SQL leaked at test generation? A: No; it is used afterward by the evaluator.', '2:30–3:45')
#6
s=slide('5. How did training work?')
table(s,.75,1.65,6.5,['Setting','Selected run'],[['LoRA rank / alpha / dropout','16 / 32 / 0.05'],['Initial learning rate','0.0002; linear decay'],['Optimizer','Paged 8-bit AdamW'],['Microbatch / accumulation','1 / 16 → effective batch 16'],['Epochs / seed','3 / 42'],['Selected training time','~2 h 9 min total']],[.51,.49],18,.56)
block(s,7.65,1.7,4.85,2.1,'Loss: next-token cross-entropy','Correct SQL tokens → prediction error\nBackpropagation → gradients\nOptimizer → adjust adapter weights',ts=22,bs=19)
block(s,7.65,4.05,4.85,2.12,'GMU Hopper','A100 40 GB MIG allocation\nSave lowest-validation-loss checkpoint\nAll 3 epochs run; not early stopping',ts=21,bs=17)
foot(s,'Full data: 6,084 examples per pass. Base weights frozen. Only SQL + EOS targets contribute to loss.')
notes(s,'The training objective is next-token cross-entropy on the correct SQL completion. It makes correct SQL tokens more likely; it does not directly reward successful database execution. I used rank 16, alpha 32 and dropout 0.05. The initial learning rate was 0.0002 with paged 8-bit AdamW. One example was processed at a time, with gradients accumulated over 16 microbatches. Three epochs were run, and the checkpoint with the lowest validation loss was selected. The all-seven model took approximately two hours and nine minutes on an A100 40 GB MIG allocation. That is measured training time, not the overall project calendar.','Q: What is an epoch? A: One pass through the usable training examples. Q: How many padding labels were masked? A: It varies; with batch size one and dynamic padding, normally no padding was needed, but all prompt labels were masked.', '3:45–4:40')
#7
s=slide('6. Automated evaluation: text and returned results')
text(s,.75,1.43,11.7,.6,'Question: List students whose department is CS.',24,NAVY,True)
code(s,.75,2.23,5.65,1.57,"SELECT name FROM students\nWHERE department = 'CS';",21)
code(s,6.85,2.23,5.65,1.57,"SELECT name FROM students\nWHERE department IN ('CS');",21)
block(s,.75,4.1,5.65,1.53,'Exact match: FAIL','Normalized token sequences differ.',ts=23,bs=20)
block(s,6.85,4.1,5.65,1.53,'Execution comparison: PASS','Both queries return the same rows.',ts=23,bs=20)
text(s,.85,5.94,11.5,.6,'Accuracy = execution-correct predictions ÷ scorable questions × 100',22,NAVY,True)
foot(s,'Illustrative equivalence. Custom metrics, not official Spider scores. Evaluator runs queries read-only with limits.')
notes(s,'Accuracy is calculated automatically, not assigned by a human. The evaluator compares normalized SQL text and separately runs predicted and reference SQL on the same SQLite database. This example shows why both are useful: equality to CS and membership in the one-item set CS express the same condition, but the SQL tokens differ. Exact match fails while execution comparison passes. Validation execution accuracy for the all-seven model was 534 correct results divided by 834, or 64.03 percent. A successful execution can still return incorrect results, and matching one database is not a universal proof of query equivalence.','Q: What happens if predicted SQL fails? A: It is execution-incorrect. Q: If reference SQL fails? A: The question is unscorable for execution. Q: Does a human score accuracy? A: No; humans can review reasons for failures separately.', '4:40–5:45')
#8
s=slide('7. Final held-out performance')
chart(s,.75,1.65,7.0,3.95,['Pretrained','Fine-tuned'],[('Execution accuracy (%)',[55.28612997,68.86517944])],[GREEN])
block(s,8.15,1.75,4.35,1.7,'+13.58 percentage points','570 → 710 correct queries',ts=24,bs=22)
block(s,8.15,3.78,4.35,1.7,'Same scoring questions','1,031 for execution\n1,034 for exact match',ts=23,bs=21)
callout(s,'Exact match also improved: 26.21% → 43.71%',5.85)
foot(s,'Three shared reference exclusions: two row-limit failures and one timeout. Selected configuration frozen before test inference.')
notes(s,'The selected adapter improved execution accuracy from 55.29 to 68.87 percent, a 13.58 percentage-point gain. Correct answers increased from 570 to 710. Both scores use the same 1,031 questions: three references exceeded the evaluator limits and were excluded from both models. Exact match can still be calculated for all 1,034 questions and increased from 26.21 to 43.71 percent. These are local-test scores on reserved public development data. The configuration was selected on validation first, so these test results were not used to choose the winning placement.','Q: Why not 1,034 for execution? A: Two reference queries exceeded 10,000 rows and one timed out at the two-second policy. Q: Is 13.58 a relative percent? A: No, percentage points.', '5:45–6:40')
#9
s=slide('8. Rank and placement: size versus location')
table(s,.75,1.65,6.05,['Q/V rank','Trainable','Val. execution'],[['8','1.09M','61.39%'],['16','2.18M','61.63%'],['32','4.36M','60.67%']],[.24,.32,.44],20,.68)
block(s,7.15,1.65,5.35,2.2,'Placement at rank 16','Q/V only: 61.63% · 2.18M\nAll seven: 64.03% · 18.46M',ts=23,bs=23)
text(s,.85,4.35,11.7,1.0,'Rank 8 nearly matched rank 16: only two fewer correct answers.\nAll-seven placement won validation, but also increased capacity 8.47×.',23)
callout(s,'More rank was not automatically better. Placement was not isolated from capacity.')
foot(s,'All figures on this slide are validation results (n=834), not held-out test results. One training seed.')
notes(s,'Rank means the size of the A and B matrices; placement means which transformations receive adapters. For Q/V adapters, ranks 8, 16 and 32 scored 61.39, 61.63 and 60.67 percent. Rank 8 was only two correct questions behind rank 16, so I do not claim that rank 16 is reliably superior. Qwen already has coding knowledge, and extra capacity need not improve generalization. At rank 16, placing adapters on all seven projections achieved 64.03 percent, versus 61.63 for Q/V. That validation result selected the final placement, but it also used substantially more trainable parameters.','Q: Which rank-specific queries improved? A: Aggregate counts alone cannot tell us; paired per-question rank analysis is needed. Q: Did you test attention-only Q/K/V/O? A: No. Only Q/V and all-seven placements were tested.', '6:40–7:35')
#10
s=slide('9. Data size and prompt experiments')
chart(s,.65,1.7,6.1,3.5,['25%','50%','100%'],[('Execution (%)',[56.9544,58.3933,61.6307])],[BLUE])
table(s,7.15,1.9,5.35,['Prompt','Base','Adapted'],[['Plain','52.64%','61.63%'],['Structured','52.04%','59.83%']],[.38,.31,.31],19,.78)
text(s,7.3,4.5,5.1,.8,'More elaborate instructions\ndid not win this comparison.',22,NAVY,True)
callout(s,'More data helped here; fixed epochs also meant more optimizer updates.')
foot(s,'Rank-16 Q/V comparisons. Selected retained examples: 1,521 / 3,045 / 6,084. Validation n=834.')
notes(s,'With 25, 50 and 100 percent of the training data, validation execution accuracy increased from 56.95 to 58.39 to 61.63 percent. This is a useful trend, but all runs used fixed epochs, so larger data also meant more optimizer updates. I cannot separate data diversity from update budget. The prompt comparison included a matching pretrained baseline for each template. Both adapters improved, but the plain template reached 61.63 percent while structured reached 59.83. This supports the plain template for my setup, not a general claim about all structured prompting.','Q: Why not retrain another 100% model? A: The reference already provides the matching 100% run. Q: What changed in structured prompts? A: Instruction wording plus explicit schema/question tags.', '7:35–8:25')
#11
s=slide('10. A real correction—and remaining limitations')
text(s,.75,1.42,11.8,.5,'Spider dev-659: “What are the names of poker players?”',23,NAVY,True)
code(s,.75,2.18,5.5,2.18,'PRETRAINED · incorrect\nSELECT Name FROM people;\n\nReturns all people.',19)
code(s,6.7,2.18,5.8,2.18,'FINE-TUNED · execution-correct\nSELECT p.Name FROM people p\nJOIN poker_player pp\n  ON p.People_ID = pp.People_ID;',18)
text(s,.8,4.77,11.6,1.0,'Overall: 201 corrections, but 61 regressions.\nOne seed; custom metrics; AI-assisted annotations await human validation.',22)
callout(s,'Conclusion: task-specific adapters helped, but valid SQL is not always correct SQL.',5.95)
foot(s,'Recorded output shown with equivalent alias formatting for readability. Schema errors: 224 → 92 on the shared test subset.')
notes(s,'This is a real recorded correction. The baseline selected every person, but the question asks specifically for poker players. The fine-tuned query joins people with poker_player using the foreign key, and its saved execution result matches the reference. This illustrates the kind of schema-related improvement observed, although one example cannot establish category-wide gains. Across the shared test set there were 201 corrections and 61 regressions. Remaining limitations include one seed, custom metrics, confounded experiment choices and provisional AI-assisted error labels. My conclusion is meaningful improvement under this protocol, not complete SQL reliability.','Q: Why did it improve? A: Task-specific supervision and greater adaptation flexibility are plausible; schema errors decreased, but the mechanism is not proven. Q: Did every query improve? A: No; there were regressions.', '8:25–9:15')
# Post-hoc SQL-complexity results, computed from frozen held-out predictions.
s=slide('11. SQL structure: gains are uneven across query types')
import json
cg=json.loads((ROOT/'analysis/final/sql_complexity_summary.json').read_text())['groups']
labels=['Simple single-table','Aggregation / grouping','One join','Multiple joins (2+)','Nested queries','Set operations / other']
table(s,.75,1.58,11.8,['Reference structure','n','Pretrained','Fine-tuned','Gain (pp)'],[[name,g['execution_n'],f"{g['base_execution_percent']:.2f}%",f"{g['selected_execution_percent']:.2f}%",f"{g['gain_pp']:+.2f}"] for name,g in zip(labels,cg)],[.38,.09,.18,.18,.17],19,.53)
callout(s,'Nested queries: +21.69 pp. Multiple joins: −8.51 pp (11 → 7 correct).',5.62)
foot(s,'Post-hoc custom structural groups; shared n=1,031. Nested/set queries take precedence over join groups. One seed; not official Spider difficulty.')
notes(s,'I analyzed the saved held-out results by reference-SQL structure. The same 1,031 scorable questions were divided into six mutually exclusive groups. Nested queries showed the largest percentage-point improvement: from 30.12 to 51.81 percent, or 25 to 43 correct out of83. Simple single-table queries improved from62 to80 percent. Importantly, non-nested queries with two or more joins regressed from23.40 to14.89 percent, or11 to7 correct out of47. The overall improvement therefore does not mean the model became better at every kind of SQL. These are descriptive post-hoc results, not new training or a claim that complexity alone caused the differences.','Q: Did you classify predicted SQL? A: No, reference SQL, ensuring matched groups. Q: Can categories overlap? A: The main table uses explicit precedence to keep rows disjoint. Q: What if all multi-join queries are tagged, including nested ones? A: Across61 such questions, accuracy still declines from21.31 to14.75 percent. Q: Which group improves most? A: Nested queries have the largest rate gain; simple queries have the largest net count gain,45.', '9:15–9:50')
#12
s=slide('12. Demo and takeaways')
text(s,.85,1.55,8.6,.8,'Open the recorded model demo',28,NAVY,True)
text(s,.9,2.6,8.8,2.3,'1  Select a question and inspect its schema.\n2  Compare baseline, adapted and reference SQL.\n3  Show one correction and one failure.\n4  Point to the held-out results.',23)
if (OUT/'assets/text2sql-demo-qr.png').exists():s.shapes.add_picture(str(OUT/'assets/text2sql-demo-qr.png'),Inches(10),Inches(2.0),width=Inches(2.2))
text(s,.9,5.13,11.6,.48,'https://chetsp.github.io/text2sql-qlora/',24,BLUE,True)
callout(s,'QLoRA improved the small model without updating its original weights.',5.95)
foot(s,'Saved outputs, not live inference. Stop the main talk here; slides 14–25 are optional technical backups.')
notes(s,'The public website lets us inspect recorded outputs generated on Hopper. It is not a live model service. Select an example, inspect the schema, compare both model queries with the reference, then show a failure as well as a correction. The headline result is 68.87 percent execution accuracy versus 55.29 percent before adaptation. The project demonstrates practical parameter-efficient adaptation with a reproducible pipeline. Thank you; the remaining slides provide supporting detail for questions.','Q: Can the professor type any question and get new model SQL? A: Not on the current static site. The editable walkthrough builds prompts and uses illustrative answers. Q: Can outputs be imported? A: Yes, recorded comparison JSON can be displayed.', '9:50–10:30 (includes brief demo)')
#13
s=slide('Backup · What exactly are A and B?');tag(s)
block(s,.75,1.95,4.3,1.35,'Original path','Input → frozen W → output',ts=23,bs=21)
block(s,.75,3.7,4.3,2.18,'Adapter path','Input → dropout → A → B\nScale and add to original output',ts=23,bs=18)
code(s,5.6,1.95,6.9,2.5,'y = W₀x + (alpha / rank) B A D(x)\n\nA: rank × input dimension\nB: output dimension × rank\nSelected scale: 32 / 16 = 2',20)
text(s,5.8,4.85,6.3,1.1,'Illustration: a 1,000 × 1,000 layer\nFull update: 1,000,000 weights\nRank-16 A/B: 32,000 weights',21)
foot(s,'Illustrative dimensions, not Qwen layer dimensions. A and B learn jointly; frozen W does not change.')
notes(s,'A projects the input into the low-rank dimension; B projects it back to the layer output size. The adapter is a parallel additive adjustment, not an entirely separate model. Both matrices are optimized. Their product has constrained rank, which is the source of parameter efficiency.','Q: Is A compression like an autoencoder? A: It is a low-rank linear projection, but this is not trained as an independent reconstruction autoencoder.')
#14
s=slide('Backup · Where are the seven projections?');tag(s)
table(s,.75,1.88,11.8,['Part','Projection','Role'],[['Attention','q_proj / k_proj','Query/key representations determine attention relevance'],['Attention','v_proj / o_proj','Values carry information; output projects combined heads'],['MLP','gate_proj','Gates features through SiLU activation'],['MLP','up_proj','Expands into intermediate feature space'],['MLP','down_proj','Projects processed features back to hidden size']],[.18,.28,.54],18,.66)
callout(s,'7 projection types × 28 decoder blocks = 196 adapted linear layers',6.0)
notes(s,'The seven names refer to layer types, not seven scalar parameters. Each matching layer receives its own A/B matrices. The selected model attaches adapters throughout 28 blocks. No adapters are manually called one by one; the existing model forward pass uses them.','Q: Does q_proj explicitly identify a table? A: No; these roles are learned representations, not hand-coded SQL rules.')
#15
s=slide('Backup · Inside one Qwen decoder block');tag(s)
for x,title,body in [(.75,'Attention','RMSNorm → Q/K/V\nRotary positions\nCausal grouped-query attention\nO projection + residual'),(4.8,'Feed-forward network','RMSNorm\nSiLU(gate(x)) × up(x)\nDown projection + residual'),(8.85,'Model dimensions','28 blocks · hidden size 1,536\n12 query / 2 KV heads\nMLP intermediate: 8,960\nContext capacity: 32,768')]:block(s,x,2.0,3.7,3.6,title,body,ts=22,bs=19)
arrow(s,4.45,3.65,4.75,3.65);arrow(s,8.5,3.65,8.8,3.65)
foot(s,'Final RMSNorm → tied language-model head → next-token logits. Internal architecture is supplied by Transformers/Qwen.')
notes(s,'Attention combines relevant preceding-token information under a causal mask. The gated feed-forward network transforms features at each position. These pretrained Qwen operations are implemented by Transformers, not newly implemented transformer blocks in the project. The saved pinned config specifies sliding-window attention disabled.','Q: Why a causal mask? A: To prevent seeing future tokens while predicting the next token. Q: What is softmax? A: It converts attention or output scores into normalized weights/probabilities.')
#16
s=slide('Backup · Loss and masking: a worked example');tag(s)
code(s,.75,1.9,11.8,1.3,'Input:   [question + schema + chat formatting] [SQL tokens + EOS]\nLabels:  [−100   −100   −100   ...            ] [correct token IDs]',19)
table(s,.85,3.65,5.6,['Probability of correct token','Loss: −ln(p)'],[['0.9','0.105'],['0.5','0.693'],['0.1','2.303']],[.65,.35],20,.57)
text(s,7.0,3.65,5.3,1.9,'More probability on the correct token\nmeans lower loss.\n\nMasked prompt labels still provide\nattention context.',22)
foot(s,'Illustrative probabilities, not measured token probabilities. SQL + EOS losses are averaged over unmasked positions.')
notes(s,'Cross-entropy penalizes low probability for the correct next token. The minus-log examples illustrate why confident correct predictions have smaller loss. -100 is an ignore index, not a token generated by the model. Labels are masked, not the input.','Q: Does training execute SQL? A: No, execution is a separate evaluator. Q: Are padding labels fixed at 2,048? A: No; 2,048 is the maximum sequence length, and dynamic padding is used.')
#17
s=slide('Backup · How adapters and optimizer are coded');tag(s)
code(s,.75,1.85,6.4,3.65,'model = prepare_model_for_kbit_training(\n    model)\nmodel = get_peft_model(model, LoraConfig(\n    r=16, lora_alpha=32,\n    lora_dropout=0.05, bias="none",\n    target_modules=config["target_modules"],\n    task_type="CAUSAL_LM"\n))',16)
code(s,7.5,1.85,5.0,3.65,'args = TrainingArguments(\n    learning_rate=0.0002,\n    optim="paged_adamw_8bit",\n    gradient_accumulation_steps=16,\n    ...\n)\ntrainer.train()',17)
callout(s,'PEFT finds matching projection names; Trainer manages backpropagation and updates.')
foot(s,'Condensed excerpts; see src/text2sql/model.py for the exact implementation. bitsandbytes supplies the optimizer.')
notes(s,'get_peft_model wraps matching linear layers with LoRA. prepare_model_for_kbit_training prepares frozen quantized training. TrainingArguments selects paged AdamW and the learning rate. Trainer handles Accelerate backward, accumulation, optimizer stepping, scheduling and clearing gradients.','Q: What does 8-bit mean? A: Eligible optimizer states are stored compactly; it does not mean all adapter weights are 8-bit. Q: Why paged? A: Managed memory helps with memory pressure. Q: Did you implement the optimizer? A: No, I used the library implementation.')
#18
s=slide('Backup · All validation results in one table');tag(s)
import csv
v=list(csv.DictReader((ROOT/'analysis/final/validation_results.csv').open()))
table(s,.75,1.83,11.8,['Configuration','Exact match','Execution','Correct / 834'],[[r['label'],f"{float(r['exact_match_percent']):.2f}%",f"{float(r['execution_percent']):.2f}%",r['correct']] for r in v],[.46,.18,.18,.18],17,.43)
foot(s,'All nine rows share the same validation IDs/hash and have zero reference errors. Custom metrics; one seed.')
notes(s,'This table distinguishes validation from final test results. The best validation execution score is 64.03 for all-seven rank16. Rank32 has a slightly higher exact match than Q/V rank16 but lower execution accuracy, showing that metrics need not rank models identically.','Q: Did you test every combination? A: No. Ablations center on Q/V rank16; all possible rank-by-placement-by-prompt combinations were not explored.')
#19
s=slide('Backup · Checkpoint selection and overfitting');tag(s)
chart(s,.75,1.85,7.0,3.8,['Epoch 1','Epoch 2','Epoch 3'],[('Q/V r16',[.2187745,.2482991,.2828218]),('All-seven r16',[.2244001,.2682384,.3327621])],[BLUE,PURPLE],maximum=.4,line=True)
text(s,8.15,2.0,4.3,2.6,'Lowest validation loss: epoch 1\n\nAll three epochs still ran.\n\nThe pipeline reloads the best-loss checkpoint before saving.',23)
callout(s,'Lower training loss alone does not prove better SQL accuracy.')
foot(s,'Validation loss and execution accuracy measure different objectives. Saved-weight identity is not independently auditable from the results archive alone.')
notes(s,'Validation loss increases after epoch1 while training loss decreases. This supports overfitting under this schedule. Best-loss selection is configured, not early stopping. A model with slightly worse loss can still have better execution accuracy.','Q: Why not just train longer? A: More fitting can hurt generalization. Q: Can we verify the exact selected weights from the archive? A: The archive lacks adapter weights and checkpoint state; retain those originals separately.')
#20
s=slide('Backup · Final paired outcomes and uncertainty');tag(s)
table(s,.75,1.9,6.05,['Paired outcome','Questions'],[['Both correct','509'],['Corrected by adapter','201'],['Regressed after adaptation','61'],['Both wrong','260']],[.72,.28],22,.68)
block(s,7.25,1.9,5.1,2.5,'Net gain = 201 − 61 = 140','Database-cluster bootstrap\n10,000 resamples · seed 42\n95% gain interval: 9.53–17.97 pp',ts=22,bs=21)
text(s,7.4,4.85,4.9,1.0,'Conditional on these trained models;\nnot uncertainty across training seeds.',20)
foot(s,'Question-weighted accuracy after resampling 20 database clusters. Gains on 18/20 databases; two database regressions.')
notes(s,'Net140 is not the total number of corrected examples. There were201 corrections offset by61 regressions. The cluster bootstrap retains database group structure and describes uncertainty for these fixed runs. It is not a repeated-seed result.','Q: Does every domain improve? A: No; battle_death and flight_2 regress. Q: Is a small rank difference statistically established? A: No.')
#21
s=slide('Backup · A regression and a reference limitation');tag(s)
block(s,.75,1.95,5.65,3.6,'Regression: dev-866','Question requests high-school grades.\nAdapter adds DISTINCT.\nDuplicate grades disappear.\nReference retains row multiplicities.\nBaseline passed; adapter failed.',ts=24,bs=21)
block(s,6.85,1.95,5.65,3.6,'Reference issue: dev-387','Stored hometown uses title case.\nReference inequality uses lowercase.\nPrediction excludes the named town;\nreference unexpectedly retains it.\nDiagnostics support a reference artifact.',ts=24,bs=21)
foot(s,'Saved scores remain unchanged. Error diagnosis is AI-assisted; independently validated human annotations are not claimed.')
notes(s,'DISTINCT is not harmless: duplicate counts matter in the implemented multiset evaluator. The second case demonstrates that reference labels also need scrutiny. Database evidence supports an issue with literal case, but no score was retrospectively revised.','Q: Are all 228 semantic mismatches model mistakes? A: No, the category means executable result disagreement; some cases involve ambiguity or reference/representation issues.')
#22
s=slide('Backup · Error analysis and future improvements');tag(s)
table(s,.75,1.9,5.8,['Shared-test category','Base','Adapted'],[['Schema errors','224','92'],['Semantic mismatches','223','228'],['Other execution errors','11','0'],['Resource limits','3','1']],[.62,.19,.19],19,.65)
text(s,7.05,1.95,5.3,3.6,'Review: 40 sampled semantic mismatches\nAI-assisted labels; human validation pending\n17 diagnostic checks across 11 cases\n\nNext: lower-LR/early-stop experiments,\nvalue grounding, SQL repair, repeated seeds,\nmatched-capacity and official evaluation.',20)
foot(s,'Future extensions were not run. Further model development should use validation and a fresh final holdout.')
notes(s,'Automated categories identify execution outcomes, while manual-style inspection asks why the SQL differs. AI-assisted labels are provisional. Diagnostics support some actual defects and some reference issues, with one partially checked case. Future work includes more careful optimization, relevant value context, syntax/schema repair and stronger evaluation.','Q: Can we use the same final test to keep tuning? A: That risks test contamination; use validation for tuning and a fresh final holdout for new claims.')
#23
s=slide('Backup · Reproducibility and contribution');tag(s)
code(s,.75,1.85,5.75,3.5,'text2sql.cli prepare\ntext2sql.cli train\ntext2sql.cli predict\ntext2sql.cli evaluate\ntext2sql.cli analyze\n\nData/config hashes + pinned revision\nRun metadata + histories + scores',19)
text(s,7.05,1.95,5.2,3.9,'Own work: preparation, experiment control,\nSQL evaluator, analysis, reporting and demo.\n\nLibraries: Transformers, PEFT, PyTorch,\nbitsandbytes, Accelerate, datasets.\n\nNot a new QLoRA algorithm.\nNot a live production SQL service.',21)
foot(s,'Repository: github.com/chetsp/text2sql-qlora · Base-model revision: 2e1fd397ee46e1388853d2af2c993145b0f1098a')
notes(s,'The implementation uses established model and adapter libraries, with a custom surrounding research pipeline. Data splits, hashes, configurations and saved per-example scores make analyses reproducible. The uploaded analysis bundle is not a full weight/database archive. The project is a solo empirical study.','Q: How does it differ from the QLoRA paper? A: It applies the method to a small coder model on Spider with task-specific ablations, bounded execution evaluation and SQL error analysis. Q: Does the model run in the website? A: No, it shows recorded results.')
#24
s=slide('Backup · References and useful links');tag(s)
refs=[('QLoRA — Dettmers et al., 2023','https://arxiv.org/abs/2305.14314'),('LoRA — Hu et al., 2021','https://arxiv.org/abs/2106.09685'),('Spider — Yu et al., 2018','https://arxiv.org/abs/1809.08887'),('Semantic evaluation — Zhong et al., 2020','https://arxiv.org/abs/2010.02840'),('Model / libraries','huggingface.co/Qwen/Qwen2.5-Coder-1.5B-Instruct\ngithub.com/huggingface/peft · /transformers\ngithub.com/bitsandbytes-foundation/bitsandbytes'),('Project + public recorded demo','github.com/chetsp/text2sql-qlora\nchetsp.github.io/text2sql-qlora/')]
y=1.8
for title,url in refs:
 text(s,.85,y,4.5,.65,title,18,NAVY,True);text(s,5.6,y,6.8,.85,url,15,GRAY);y+=1.15 if title=='Model / libraries' else .72
notes(s,'Cite the original method papers, benchmark and software. Qwen declares Apache-2.0; retain dataset attribution and applicable license notices for redistributed excerpts. No 7B experiment or commercial-product benchmark was performed.','Q: Which alternative models could be tested? A: Qwen7B, other coder or SQL-specialized checkpoints, subject to hardware, licensing and fair evaluation.')
assert len(R.slides)==25
# Mark technical backups hidden in normal slide-show navigation; still editable and included in PDF.
for sl in list(R.slides)[13:]:sl._element.set('show','0')
R.core_properties.title='Text-to-SQL with QLoRA — explained presentation';R.core_properties.author='Chetana Patel'
R.save(OUT/'text2sql-qlora-explained.pptx')
d=Document();sec=d.sections[0];sec.top_margin=sec.bottom_margin=sec.left_margin=sec.right_margin=DInches(.8)
d.styles['Normal'].font.name='Calibri';d.styles['Normal'].font.size=DPt(11)
d.add_heading('Presentation speaking guide and questions',0)
d.add_paragraph('Chetana Patel | 13 main slides (about 10–11 minutes including a brief demo) + 12 technical backup slides. Backup slides are hidden during the default PowerPoint slideshow. The PDF includes all slides.')
for i,title,n in GUIDE:
 d.add_heading(f'Slide {i}: {title}',1)
 for section in n.split('\n\n'):d.add_paragraph(section)
d.save(OUT/'text2sql-qlora-explained-speaking-guide.docx')
(OUT/'text2sql-qlora-explained-speaking-guide.txt').write_text('\n\n'.join(f'SLIDE {i}: {title}\n{n}' for i,title,n in GUIDE))
print('Created editable 25-slide presentation, speaker notes and DOCX/TXT speaking guide.')
