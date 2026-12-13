# AGENTS.md — Text-to-SQL QLoRA Fine-tune (P3, AI Engineering)

Also follow: `c:\Lakki_projects_VSCODE\portfolio-website\agent-kit\COMMON_RULES.md`

## Goal
Fine-tune a small open model (1–3B, e.g. Qwen2.5-Coder-1.5B-Instruct or similar permissively licensed model; confirm the choice with the user) with **QLoRA** to translate English questions into DuckDB SQL over the **gold schema of `dsa-lakehouse-pipeline`** (P1). Show a measured improvement over the base model on a held-out set using **execution accuracy**.

## Compute constraint
Training must fit **free** GPUs: Kaggle notebooks (T4/P100) or Google Colab free T4. So 4-bit loading, LoRA r ≤ 16, seq len ≤ 1024, ≤ ~2 h per run. Training runs as a notebook or script that the **user** runs on Kaggle/Colab. The agent prepares everything and can run CPU-only smoke tests locally.

## Stack
`transformers`, `peft`, `trl` (SFTTrainer), `bitsandbytes`, `datasets`, `duckdb`, `sqlglot`, Weights & Biases (free) or TensorBoard, Hugging Face Hub.

## Pipeline
```mermaid
flowchart LR
  SCH[P1 gold schema + sample warehouse.duckdb] --> GEN[question/SQL pair generator<br/>templates + LLM paraphrase]
  PUB[public text-to-SQL subset<br/>check licence] --> MIX
  GEN --> VAL[validate: sqlglot parse + execute on DuckDB]
  VAL --> MIX[dataset: train / val / test, split by template]
  MIX --> TR[QLoRA SFT on Kaggle/Colab]
  TR --> HUB[(HF Hub adapter + model card)]
  HUB --> EV[eval harness: execution accuracy<br/>base vs tuned vs API baseline]
```

## Hard requirements
1. **Every training example is validated by execution**: it parses with sqlglot and runs on DuckDB without error. Broken pairs are dropped and counted.
2. **No leakage:** test questions use templates/tables held out from training. Document the split.
3. **Execution accuracy** = result sets match (order-insensitive unless ORDER BY). String-match metrics are secondary only.
4. Eval harness `python -m t2s.eval --model <id|adapter>` runs the same 100+ test questions against base, tuned, and optionally an API model, then writes `results/eval.json` + a Markdown table.
5. Model card on HF Hub: data, training config, metrics, limitations, licence of base model and data.
6. Until P1 exists, use a small synthetic DuckDB with the same gold schema (`fixtures/make_fixture_db.py`).

## Layout
```
src/t2s/          schema.py, generate.py, validate.py, dataset.py, prompt.py, eval.py
notebooks/        train_qlora_kaggle.ipynb (self-contained, user runs it)
fixtures/         tiny DuckDB builder
results/          eval outputs (committed, small)
```
