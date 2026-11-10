# Parameter-Efficient Fine-Tuning of a Small Language Model for Text-to-SQL Generation with QLoRA: An Empirical Study

**Project Progress Report — Chetana Patel | Solo project | November 10, 2026**

## 1. Project objective and current status

This solo implementation project investigates whether parameter-efficient fine-tuning can improve a small language model on text-to-SQL generation. The input is a natural-language question together with a database schema, and the output is a SQLite query. The main model is Qwen2.5-Coder-1.5B-Instruct. QLoRA combines a frozen, quantized base model with trainable low-rank adapters, reducing the parameters that must be optimized [1, 2]. The broader study will compare adapter rank, adapter placement, training-set size, and prompt format.

As of November 10, 2026, the pretrained baseline has successfully completed evaluation on the target Spider data, and the first QLoRA training run is actively optimizing on GMU Hopper. Thus, the project has progressed beyond environment setup: both target-data inference/evaluation and adapter training have run. The adapted model has not yet completed training or evaluation, so improvement over the baseline is not yet established.

## 2. Implementation and reproducibility

A Python pipeline has been implemented for dataset preparation, prompt construction, answer-only causal-language-model training, base/adapter inference, SQL evaluation, error review, and result plots. It uses Hugging Face Transformers, PEFT, Accelerate, datasets, and bitsandbytes rather than implementing quantization or LoRA kernels from scratch [4, 5]. TRL was considered in the proposal but is not used in the current implementation. Eleven CPU regression tests previously passed, covering such behavior as grouped data splits, answer-token masking, SQL normalization, bounded execution, and read-only restrictions. Synthetic integration checks exercised evaluation and plotting; these checks are distinct from empirical model results.

The source is maintained in the private repository chetsp/text2sql-qlora. The model revision is pinned to 2e1fd397ee46e1388853d2af2c993145b0f1098a. Preparation records SHA-256 hashes of the source and processed data. Experiment configurations are stored in JSON; training is configured to save adapter weights, loss history, software versions, and run metadata. Those training artifacts will be checked after completion.

## 3. Dataset and evaluation split

The study uses the original Spider benchmark with schema metadata and SQLite databases [3]. The processed split contains 6,166 training questions across 126 databases, 834 validation questions across 14 databases, and 1,034 held-out local-test questions across 20 databases. Validation is formed by holding out databases from Spider training data with seed 42; the original Spider development set serves as the local test. These are database-disjoint splits. The released original test files were present in the download but are not used in this protocol. The schema prompt supplies tables, columns, types, and key relationships. The optional sql-create-context development dataset has not been used.

## 4. Baseline execution and measured results

The unfine-tuned Qwen2.5-Coder-1.5B-Instruct baseline was run on GMU Hopper using a Slurm GPU batch job (3612504). It used 4-bit base-model loading, the reference prompt, greedy decoding, and a maximum of 256 generated tokens. Evaluation produced predictions and per-question scores for all 834 validation questions. The resulting metrics provide a fixed comparison point for the first adapter.


| Validation measure | Observed result |
|---|---|
| Questions evaluated | 834 |
| Normalized exact-match accuracy | 21.82% (182 / 834) |
| Execution accuracy | 52.64% (439 / 834) |
| Reference execution errors | 0 |
| Schema-related prediction errors | 148 |
| Other execution errors | 11 |
| Executable semantic mismatches | 236 |

Exact match uses the project's token-normalization rules; it is not official Spider exact-set-match accuracy. Execution accuracy compares predicted and reference results on the supplied SQLite database, preserving duplicate rows and respecting reference-query ordering. Invalid predictions count as failures. The baseline had no reference execution failures, so all 834 examples contributed to execution accuracy. These single-database execution results are not official Spider test-suite scores.

The higher execution score relative to exact match is consistent with some queries producing the same results despite different SQL text, although coincidental equivalence on a particular database is also possible. Automatic error labels identify 148 schema failures and 236 executable queries with different results. The latter require manual inspection before assigning causes such as incorrect joins, filters, aggregation, or ordering. The results do not yet support conclusions about which fine-tuning choices work best.

## 5. Evidence that QLoRA training is running

After a CUDA batch check succeeded with PyTorch 2.6.0+cu124 on an NVIDIA A100 40 GB MIG slice, the first training job (3612939) entered the running state on gpu014. Its log reports 2,179,072 trainable parameters out of 1,545,893,376 parameters, or 0.1410% using the loader's reported counts. At the observed checkpoint in the live log, training had reached step 18 of 1,140 planned optimizer steps. An earlier log entry reported loss 0.2766, gradient norm 0.25035, and epoch 0.03. These are direct signs of optimization on the target data, not evidence of improved text-to-SQL accuracy.

The reference configuration uses LoRA rank 16 and alpha 32 on query/value projections, dropout 0.05, learning rate 0.0002, three epochs, microbatch size one, and gradient accumulation of 16. It applies NF4 quantization with double quantization, a 2,048-token training limit, and prompt/padding label masking. Overlength training examples are dropped rather than truncating the SQL; the retained-example counts will be reported from the completed run.

## 6. Modifications, challenges, and next steps

The original objectives remain unchanged. The 1.5B model is the primary study; the 7B comparison and a demo remain optional. The main operational change is to use Slurm batch jobs because interactive GPU sessions repeatedly terminated shortly after allocation, whereas batch CUDA tests and baseline evaluation succeeded. A 40 GB MIG slice was selected when the requested 20 GB slices were unavailable. No 40 GB memory requirement has been established; actual peak training memory remains to be measured.

The running job reports warnings about SDPA/sliding-window attention, the host kernel version, and automatic label-name detection in PEFT Trainer. Training is advancing despite these warnings. Before interpreting fine-tuned results, I will check the attention configuration and verify that validation loss is logged and checkpoint selection works; explicit label_names=["labels"] may be needed for evaluation. The kernel is managed by Hopper administrators. The baseline's sampling-parameter warnings do not enable sampling because do_sample=False. Model/dataset licensing and attribution records also need to be finalized; the Spider distribution page identifies CC BY-SA 4.0, while the exact model revision's license and notices will be retained.

The immediate next step is to complete the reference training run and evaluate the saved adapter on the same 834 validation examples. The subsequent one-factor comparisons are ranks 8 and 32; query/value adapters versus attention-and-MLP projections; 25%, 50%, and 100% nested training subsets; and plain versus structured prompts with matching unfine-tuned baselines. Fixed epochs change the number of updates with dataset size, and changing placement also changes parameter count; both confounds will be discussed. Settings will be finalized using validation data before held-out evaluation. Remaining work includes manual error categorization, learning-curve analysis, figures/tables, and the final report. Repeated-seed experiments will be added if compute and time permit; no multi-seed uncertainty estimate is claimed at this stage.

## References

[1] T. Dettmers et al. (2023). QLoRA: Efficient Finetuning of Quantized LLMs. https://arxiv.org/abs/2305.14314

[2] E. J. Hu et al. (2021). LoRA: Low-Rank Adaptation of Large Language Models. https://arxiv.org/abs/2106.09685

[3] T. Yu et al. (2018). Spider: A Large-Scale Human-Labeled Dataset for Complex and Cross-Domain Semantic Parsing and Text-to-SQL. https://arxiv.org/abs/1809.08887. Dataset: https://yale-lily.github.io/spider

[4] T. Wolf et al. (2020). Transformers: State-of-the-Art Natural Language Processing. https://aclanthology.org/2020.emnlp-demos.6/

[5] Hugging Face. PEFT, Accelerate, and datasets libraries; bitsandbytes project. https://github.com/huggingface/peft; https://github.com/huggingface/accelerate; https://github.com/huggingface/datasets; https://github.com/bitsandbytes-foundation/bitsandbytes. Run versions: PEFT 0.15.2, Accelerate 1.6.0, datasets 3.5.0, bitsandbytes 0.45.5; Transformers 4.51.3.

[6] Qwen Team (2024). Qwen2.5-Coder-1.5B-Instruct model card. https://huggingface.co/Qwen/Qwen2.5-Coder-1.5B-Instruct (revision recorded in Section 2).
