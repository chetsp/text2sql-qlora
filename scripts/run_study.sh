#!/usr/bin/env bash
set -euo pipefail
DATA=${1:-data/processed}
DB=${2:-data/spider/database}
# Prompt ablations require a matching unfine-tuned baseline.
for name in reference structured; do
  mkdir -p "runs/base_$name"
  python -m text2sql.cli predict --config "configs/$name.json" --data "$DATA/validation.jsonl" --output "runs/base_$name/predictions.jsonl"
  python -m text2sql.cli evaluate --data "$DATA/validation.jsonl" --predictions "runs/base_$name/predictions.jsonl" --db-root "$DB" --output "runs/base_$name/evaluation"
done
# Validation comparisons first. Test only preselected reference and base afterwards.
for name in reference rank8 rank32 all_linear fraction25 fraction50 structured; do
  python -m text2sql.cli train --config "configs/$name.json" --data "$DATA" --output "runs/$name"
  python -m text2sql.cli predict --config "configs/$name.json" --data "$DATA/validation.jsonl" --adapter "runs/$name/adapter" --output "runs/$name/predictions.jsonl"
  python -m text2sql.cli evaluate --data "$DATA/validation.jsonl" --predictions "runs/$name/predictions.jsonl" --db-root "$DB" --output "runs/$name/evaluation"
done
python -m text2sql.cli analyze --runs runs --output results/validation
for name in base reference; do
  extra=()
  if [[ "$name" == reference ]]; then extra=(--adapter runs/reference/adapter); fi
  mkdir -p "final_runs/$name"
  python -m text2sql.cli predict --config configs/reference.json --data "$DATA/test.jsonl" "${extra[@]}" --output "final_runs/$name/predictions.jsonl"
  python -m text2sql.cli evaluate --data "$DATA/test.jsonl" --predictions "final_runs/$name/predictions.jsonl" --db-root "$DB" --output "final_runs/$name/evaluation"
done
python -m text2sql.cli analyze --runs final_runs --output results/test
