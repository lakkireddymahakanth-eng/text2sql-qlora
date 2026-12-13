# TASKS — Text-to-SQL QLoRA

## M0 Scaffold
- [x] `git init`, pyproject (training deps as an optional extra `[train]`), ruff, pytest, CI (CPU-only tests)

## M1 Schema + fixture warehouse
- [x] `fixtures/make_fixture_db.py` builds a tiny DuckDB matching P1's gold star schema (synthetic rows)
- [x] `schema.py` renders the schema as compact DDL text for prompts
- **Accept:** tests build the fixture and run a sample join query.

## M2 Dataset
- [x] Template-based question/SQL generator covering filters, aggregates, group-by, joins, date ranges, top-k
- [ ] Optional paraphrasing (ask the user which free LLM API to use; cache outputs)
- [x] Execution validation + drop stats; split by template family
- **Accept:** `data/stats.md` shows counts per split, % dropped, and template coverage.

## M3 Eval harness (before training)
- [ ] Execution-accuracy evaluator with timeouts, read-only DB connection
- [ ] Run the **base** model (CPU/GPU) and record the baseline
- **Accept:** `results/eval.json` with a base-model score.

## M4 Training notebook
- [ ] Self-contained Kaggle/Colab notebook: install, load 4-bit, LoRA, SFTTrainer, push adapter to HF Hub (token from Kaggle secrets)
- [ ] Hand off to the user to run. **Do not claim results until the user reports them.**
- **Accept:** a CPU dry-run on 10 examples with a tiny model finishes locally.

## M5 Results
- [ ] Evaluate the tuned adapter; comparison table base vs tuned (vs API model if available)
- [ ] Error analysis: 10 failure cases categorised
- [ ] Model card + README with real numbers and training cost/time
