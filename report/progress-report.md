# Parameter-Efficient Fine-Tuning of a Small Language Model for Text-to-SQL Generation with QLoRA: An Empirical Study

**Project Progress Report — Chetana Patel **

Status: completed baseline and rank ablations; remaining experiments pending.

## 1. Objective and progress summary

This implementation project studies whether QLoRA can improve a small pretrained language model on text-to-SQL generation. Given a natural-language question and database schema, the model must generate a SQLite query. The main model is Qwen2.5-Coder-1.5B-Instruct. QLoRA trains low-rank adapters while keeping the quantized base model frozen, reducing the parameters updated during training [1, 2]. The planned empirical study examines adapter capacity, adapter placement, training-set size, prompt format, and remaining errors.

The environment and evaluation pipeline are operational on GMU Hopper. A pretrained baseline has completed evaluation on Spider, and three QLoRA configurations (ranks 8, 16, and 32) have completed training and validation SQL evaluation. All three adapters outperform the unfine-tuned baseline on the same validation examples. The best observed execution accuracy is 61.63% at rank 16, compared with 52.64% for the baseline. This is validation evidence; held-out test performance has not yet been measured.

## 2. Implemented approach and reproducibility

The Python pipeline implements data preparation, schema-aware prompts, training, base/adapter inference, exact-match and execution scoring, error review outputs, and plotting. Model loading and optimization use Transformers 4.51.3, PEFT 0.15.2, Accelerate 1.6.0, datasets 3.5.0, bitsandbytes 0.45.5, and PyTorch 2.6.0+cu124 [4, 5]. The project supplies the experiment and evaluation logic; it does not reimplement these libraries. TRL was considered in the proposal but is not used. Eleven CPU regression tests previously passed, covering data splitting, answer-label masking, SQL normalization, read-only execution, deadlines, and result comparison. Synthetic integration checks are kept separate from research results.

All reported configurations use model revision 2e1fd397ee46e1388853d2af2c993145b0f1098a. Data preparation records SHA-256 hashes, and the reported evaluations have identical validation-file hashes. Training saves adapter weights, configuration, retained-example counts, loss history, and resource metadata. Code is maintained in the private GitHub repository chetsp/text2sql-qlora. Slurm batch jobs run the experiments on A100 40 GB MIG slices. A CUDA tensor-operation check succeeded before training.

## 3. Target data and protocol

The target dataset is original Spider, including schemas and SQLite databases [3]. A seed-42 database holdout from Spider training data produces 6,166 training questions across 126 databases and 834 validation questions across 14 databases. The original public development set is reserved as a local test: 1,034 questions across 20 additional databases. The database sets are disjoint. The released original test files are not used in this protocol. Prompts include table/column names, types, and key relationships. The optional sql-create-context dataset has not been used. The model configuration will be finalized using validation results before local-test evaluation.

## 4. Completed baseline and adapter-capacity experiments

The baseline uses the same 4-bit model-loading approach and plain prompt as the fine-tuned runs, without adapters. Inference is greedy with at most 256 new tokens. Adapter runs use NF4 with double quantization, Q/V projection adapters, alpha equal to twice rank, dropout 0.05, learning rate 0.0002, three epochs, microbatch size one, and gradient accumulation of 16. Training masks prompt and padding labels and drops examples longer than 2,048 tokens instead of truncating their SQL. The rank-16 run retained 6,084 training examples and excluded 82 overlength examples; all 834 validation examples were retained. Rank was the intended sole configuration difference across the capacity comparison.


| Validation result | Base | Rank 8 | Rank 16 | Rank 32 |
|---|---|---|---|---|
| Trainable parameters | 0 | 1,089,536 | 2,179,072 | 4,358,144* |
| Normalized exact match | 21.82% | 31.41% | 31.77% | 32.85% |
| Execution accuracy | 52.64% | 61.39% | 61.63% | 60.67% |
| Execution-correct / 834 | 439 | 512 | 514 | 506 |
| Schema errors | 148 | 106 | 114 | 86 |
| Other execution errors | 11 | 9 | 5 | 7 |
| Semantic mismatches | 236 | 207 | 201 | 235 |

*Rank-32 parameter count is derived from the same adapter dimensions and doubled rank; confirm against its run metadata. Metric and error counts come from completed evaluation outputs. Each run evaluated 834 questions with zero reference execution errors.

Rank 16 improves execution accuracy by 8.99 percentage points and exact match by 9.95 points over the baseline. It produces 75 more execution-correct queries in aggregate; this is not a count of paired corrections, because some examples may improve while others regress. Rank 8 is only two execution-correct queries below rank 16 while using half its trainable parameters. Rank 32 has the highest exact match but lower execution accuracy than both smaller adapters. Therefore, increasing rank did not produce a monotonic execution improvement in this single seed experiment. These small adapter-to-adapter differences do not establish statistical significance or equivalence.

## 5. Evidence of training and checkpoint selection

The rank-16 job completed successfully with exit code 0 in 1 hour 48 minutes 59 seconds, including prediction and evaluation. Training itself took about 86.6 minutes. Its metadata reports 2,179,072 trainable parameters and approximately 4.77 GiB peak PyTorch-allocated GPU memory; this excludes some device overhead. Validation losses were 0.2188, 0.2483, and 0.2828 across the three epochs. Trainer state confirms checkpoint-381, from epoch 1, was selected as best. The final adapter is saved under runs/reference/adapter.

The corrected rank-8 job finished training in about 87.1 minutes and produced the reported SQL scores. Its validation loss increased from 0.2180 at epoch 1 to 0.2570 at the final epoch. Rank-32 job 3649420 trained in about 87.1 minutes and also produced complete validation predictions. Best checkpoint details for ranks 8 and 32 remain to be archived explicitly. Falling training loss together with increasing validation loss in the observed histories suggests overfitting, supporting selection by validation loss rather than simply using the final epoch.

## 6. Metric interpretation and preliminary error analysis

Normalized exact match is the project's token comparison metric, preserving quoted values while normalizing unquoted case and trailing semicolons. It is not official Spider exact set match accuracy. Execution evaluation runs queries against read only SQLite databases with deadlines and row limits, compares row multisets, and preserves order when the reference has an outer ORDER BY. Equal results on a single database can occur by coincidence; these scores are not official Spider test suite accuracy. No local test or official test performance is claimed.

Schema error counts decrease from 148 in the baseline to 86 at rank 32, but rank 32 also has 235 executable semantic mismatches compared with 201 at rank 16. This shows why fewer schema failures or higher exact match alone cannot explain overall execution performance. Manual review is still required to distinguish wrong joins, filters, aggregation, projections, and ordering. Automatic error labels are heuristic and do not diagnose these semantic causes reliably.

## 7. Changes to the plan, challenges, and remaining work

The original research goals are unchanged. The 1.5B model remains primary; a 7B comparison and demo are optional. Operationally, batch jobs replaced interactive GPU sessions after repeated startup failures. A rank-8 launch initially failed because a generated script altered the project directory; correcting that path resolved the issue before training. The runs emit attention/kernel compatibility warnings, which will be documented and checked before final claims. Although PEFT warned about automatic label name detection, validation loss was recorded and rank-16 best checkpoint selection was verified. A missing git warning affected source version recording, but did not stop generation/evaluation.

The next experiments compare Q/V adapters against adapters on attention and MLP projections, nested 25%/50%/100% training subsets, and plain versus structured prompts with matching baselines. Fixed epochs change update budgets with data size, and placement changes parameter count; these confounds will be acknowledged. After validation based selection, the chosen adapter and baseline will be evaluated once on the reserved local test. Remaining analysis includes manual error categorization, learning curves, figures, and the final report. Repeated seeds and database level uncertainty estimates will be added if feasible; no such uncertainty estimates exist yet. Dataset/model license and attribution records must also be completed. This update demonstrates successful baseline execution and adapter training on the target data, while the full ablation study remains in progress.

Note:
All baseline evaluations and QLoRA fine-tuning experiments were conducted on George Mason University’s Hopper cluster using NVIDIA A100 GPUs with 40 GB MIG allocations, with jobs scheduled through Slurm.

## References

[1] Dettmers, T., et al. (2023). QLoRA: Efficient Finetuning of Quantized LLMs. https://arxiv.org/abs/2305.14314

[2] Hu, E. J., et al. (2021). LoRA: Low-Rank Adaptation of Large Language Models. https://arxiv.org/abs/2106.09685

[3] Yu, T., et al. (2018). Spider: A Large-Scale Human-Labeled Dataset for Complex and Cross-Domain Semantic Parsing and Text-to-SQL. https://arxiv.org/abs/1809.08887. Data: https://yale-lily.github.io/spider

[4] Wolf, T., et al. (2020). Transformers: State-of-the-Art Natural Language Processing. https://aclanthology.org/2020.emnlp-demos.6/

[5] Hugging Face software: https://github.com/huggingface/peft; https://github.com/huggingface/accelerate; https://github.com/huggingface/datasets. Quantization: https://github.com/bitsandbytes-foundation/bitsandbytes. Versions are listed in Section 2.

[6] Qwen Team (2024). Qwen2.5-Coder-1.5B-Instruct model card. https://huggingface.co/Qwen/Qwen2.5-Coder-1.5B-Instruct. Pinned revision is listed in Section 2.
