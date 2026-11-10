# Parameter-Efficient Fine-Tuning of a Small Language Model for Text-to-SQL Generation with QLoRA: An Empirical Study

**Chetana Patel**  
**Solo project**  
Course / Instructor / Institution / Submission date: [complete]

## Abstract
[Complete after GPU experiments: dataset protocol, model revision, base and adapted scores, main ablations, uncertainty and limitations. No model performance results currently exist.]

## 1. Introduction and research questions
Can QLoRA improve Qwen2.5-Coder-1.5B-Instruct on cross-domain text-to-SQL? How do adapter rank, placement, training-set size and prompt format affect performance? Which errors remain? Improvement is a falsifiable hypothesis.

## 2. Approach
The frozen base is loaded in 4-bit NF4 with double quantization. LoRA adapters train on SQL completion tokens with causal cross-entropy; prompts and padding are masked. The implementation uses custom orchestration with Transformers Trainer, PEFT and bitsandbytes. Cite the exact software versions from environment.txt. Include dataset source/license, manifests, database-disjoint splits, prompt examples, dropped-example counts and trainable parameter counts. Describe the validation-loss checkpoint selection and public-dev local-test distinction.

## 3. Experimental protocol
Reference: rank 16, alpha 32, Q/V adapters, dropout .05, learning rate 0.0002, three epochs, effective batch 16 on a single GPU, maximum sequence length 2048, greedy generation with 256 new-token limit. Compare rank 8/32, all seven projections, 25%/50% data and structured prompts one factor at a time. Quantized no-adapter baselines must match each prompt. Explain update-budget and placement-capacity confounds. State seeds, GPU, wall time, peak allocated memory, revisions and package versions. Freeze the final configuration before examining test outcomes.

## 4. Results
**Pending GPU experiments; do not treat synthetic smoke-check scores as research results.**

| Validation run | Examples retained | Trainable params | Exact match | Execution accuracy | Runtime / peak memory |
|---|---:|---:|---:|---:|---|
| Base / plain | — | 0 | pending | pending | pending |
| Reference | pending | pending | pending | pending | pending |
| Rank 8 / 32 | pending | pending | pending | pending | pending |
| All projections | pending | pending | pending | pending | pending |
| Data 25% / 50% | pending | pending | pending | pending | pending |
| Structured / matched base | pending | pending | pending | pending | pending |

Report held-out base/reference separately. Include denominators, reference failures, exact-match definition and execution comparison policy. Add results CSV/bar figures and learning curves from the analysis command. Distinguish custom metrics from official Spider scores. For repeated seeds report mean/std; if absent state single-seed uncertainty.

## 5. Error analysis
Manually annotate semantic mismatches using schema, joins, filters, aggregation, projection and ordering/limit categories. Include the sample selection rule, denominator, category counts and representative cases. Discuss ambiguity and multi-error cases. Check whether high validation loss or train/validation divergence aligns with overfitting. Investigate negative results without tuning on the test set.

## 6. Discussion and limitations
Discuss generalization across databases, quantized baseline fairness, single-database execution coincidences, strict result comparison, query timeouts, overlength-example exclusion, generation truncation and compute constraints. Context-dataset exact match is a development metric, not a substitute for Spider execution. Do not claim measured improvement until actual runs demonstrate it.

## 7. Reproducibility and conclusion
Provide commands, code/version archive, upstream model commit, data hashes, configurations and licenses. Conclude from actual evidence, including negative outcomes. This scaffold follows a generic academic structure; apply the course's exact rubric when available.

## References
Dettmers, T., et al. (2023). QLoRA: Efficient Finetuning of Quantized LLMs. https://arxiv.org/abs/2305.14314

Hu, E. J., et al. (2021). LoRA: Low-Rank Adaptation of Large Language Models. https://arxiv.org/abs/2106.09685

Yu, T., et al. (2018). Spider: A Large-Scale Human-Labeled Dataset for Complex and Cross-Domain Semantic Parsing and Text-to-SQL. https://arxiv.org/abs/1809.08887

Wolf, T., et al. (2020). Transformers: State-of-the-Art Natural Language Processing. https://aclanthology.org/2020.emnlp-demos.6/

Hugging Face. PEFT. https://github.com/huggingface/peft (record version and access date).

Qwen Team (2024). Qwen2.5-Coder. https://huggingface.co/Qwen/Qwen2.5-Coder-1.5B-Instruct (record revision).

Optional upstream benchmark validation: Zhong, R., Yu, T., & Klein, D. (2020). Semantic Evaluation for Text-to-SQL with Distilled Test Suites. https://arxiv.org/abs/2010.02840
