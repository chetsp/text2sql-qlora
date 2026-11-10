# Parameter-Efficient Fine-Tuning for Text-to-SQL with QLoRA
**Chetana Patel — Solo project**

A custom training, evaluation, experiment and analysis pipeline using Transformers and PEFT. TRL is not used. No empirical model results are bundled: this implementation was built in a CPU-only environment without PyTorch. CPU tests and synthetic SQLite integration checks validate pipeline logic, not model improvement. GPU training, real data evaluation, license review, and report completion remain required.

## Install and validate
```bash
python -m venv .venv
source .venv/bin/activate
pip install -e '.[train,plots]'
python -m unittest discover -s tests -v
python scripts/smoke.py
```
Python 3.10+ and a compatible NVIDIA CUDA installation are required for QLoRA. Start with a 16 GB GPU for the 1.5B configuration; this is an estimate, not a measured requirement. Reduce sequence length/accumulation settings if needed. The optional 7B comparison requires a separate config and capacity check. The 7B run is not part of the default study. CPU-only validation needs only `pip install -e '.[plots]'`; no ML stack is imported for scoring.

## Dataset and license gate
Obtain the original Spider distribution from https://yale-lily.github.io/spider. Keep `train_spider.json`, `dev.json`, `tables.json` under `data/spider`, and databases under `data/spider/database/<db_id>/<db_id>.sqlite`. Do not distribute the downloaded data in this repository. Check upstream dataset terms and attribution before downloading/using it; record source URL, version, license text/date in `report/licenses.md`. Model cards describe Qwen2.5-Coder models as Apache 2.0; verify the exact pinned model revisions and retain notices. The sql-create-context dataset card currently requires independent license verification; metadata is not a legal guarantee.

```bash
text2sql prepare --source spider --input data/spider --output data/processed
# Optional fast data path (exact match only; no execution databases supplied):
text2sql prepare --source context --output data/context
```
Spider training databases are split into train and validation with a fixed seed; public dev is the local held-out test. This is not Spider's hidden official test. `train_others.json` is excluded explicitly. Schemas include column types, primary key annotations and foreign key relationships; composite primary keys are hints rather than executable DDL. Data manifests include source/split checksums. Context data uses exact-schema groups and deduplicates triples; related schemas can still leak, so do not claim Spider-like cross-domain evaluation.

## Reproducible study
Before a real run replace `revision: main` in all JSON configs with the **same Hugging Face commit SHA** and archive the configs. Resolved model commit and package versions are recorded after training. Select any final settings on validation only. Do not change them after inspecting test predictions.

```bash
bash scripts/run_study.sh data/processed data/spider/database
```
The script trains seven runs: reference rank 16 on Q/V projections, ranks 8 and 32, seven attention/MLP projections, 25% and 50% training subsets, and a structured prompt. Subsets are nested under the same seeded shuffle. Alpha/rank stays 2. Each comparison changes one factor. Fixed epochs mean larger datasets also receive more optimizer updates; discuss this confound rather than attributing all gains to diversity. Placement changes trainable parameter count as well as location. Add a matched-parameter comparison if making causal claims about placement.

All comparisons use identical quantized base weights and greedy generation; the base receives the same prompt but no adapter. Structured prompts receive their own base comparison. Adapter training masks all prompt/padding tokens; complete examples exceeding the sequence limit are dropped and counted instead of truncating SQL. The best epoch uses validation loss, not test scores. The default final comparison is preselected reference versus base. For a validation-selected alternative, explicitly edit the final-run adapter and corresponding prompt config before opening test results.

For uncertainty estimates, repeat the frozen design with seeds 13, 42 and 87 in separate run directories. Report mean/std across seeds, and preferably paired bootstrap confidence intervals across test databases. These repeats are a recommended extension and are not silently claimed by the single-seed script.

## Individual commands
```bash
text2sql train --config configs/reference.json --data data/processed --output runs/reference
text2sql predict --config configs/reference.json --data data/processed/validation.jsonl --output runs/base/predictions.jsonl
text2sql predict --config configs/reference.json --data data/processed/validation.jsonl --adapter runs/reference/adapter --output runs/reference/predictions.jsonl
text2sql evaluate --data data/processed/validation.jsonl --predictions runs/reference/predictions.jsonl --db-root data/spider/database --output runs/reference/evaluation
text2sql analyze --runs runs --output results/validation
```
Do not overwrite training runs; a nonempty output directory fails. Inference/evaluation outputs can be regenerated. Every prediction ID must match the dataset exactly. Evaluation saves per-example outputs, metric denominators, input hashes, automatic error categories, and a manual review queue. Analyze refuses to compare different evaluation-file hashes.

## Metrics and error analysis
Normalized exact match is custom token comparison: unquoted keywords/identifiers are lowercased and trailing semicolons ignored. Quoted strings/identifiers retain case. It is **not official Spider exact set match** or semantic equivalence. Execution uses SQLite read-only connections with authorizer restrictions, a VM deadline and row cap. Results compare row multisets (including duplicate counts), preserving row order only when reference SQL has an outer ORDER BY. Column order and value equality are strict; numeric tolerance and interchangeable columns are not implemented. Equal results on one database can occur by coincidence. For publication benchmark claims also run the upstream Spider evaluator and test-suite evaluation, reporting their versions separately.

Invalid reference executions are reported and excluded from the execution denominator; prediction errors count as failures. Context data without database paths has no execution score. Row caps/timeouts count as prediction failures, or reference exclusions when the reference exceeds limits. SQLite VM deadlines are not a full OS sandbox: use a separate resource-limited container for arbitrary public submissions.

Review every `semantic_review` record (or a fixed seeded sample) for wrong joins, filters, aggregation/grouping, projection, ordering/limit, and other semantic errors. Use `manual_category` and `notes` in `review.jsonl`; retain original predictions. Automatic schema/syntax labels are heuristics. Wrong joins cannot be identified reliably from an execution mismatch alone. For mixed failures record one primary label plus secondary notes. Report category counts and representative question/schema/reference/prediction examples without claiming automatic semantic diagnosis.

## Deliverables
- `src/text2sql/`: preparation, QLoRA training, inference, scoring and plots.
- `configs/`: controlled experiment matrix; `scripts/run_study.sh`: validation and held-out protocol.
- `tests/`: real SQLite regression checks; `scripts/smoke.py`: synthetic integration check.
- `report/report.md`: course-style report scaffold with cover page and citations.
- Optional demo: use the `predict` command on a JSONL question/schema input and show SQL without executing against user databases. A hosted web demo is intentionally optional.

The original proposal's improvement goal is a hypothesis, not a guaranteed outcome. Negative results must be reported. The actual course rubric was not supplied; adapt the scaffold to its exact formatting requirements.

To launch the optional local demo after GPU training:
```bash
pip install -e '.[demo]'
python -m text2sql.demo --config configs/reference.json --adapter runs/reference/adapter
```
It loads the adapter once, serves on localhost and never executes generated SQL.
