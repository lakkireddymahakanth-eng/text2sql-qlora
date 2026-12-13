# Text-to-SQL QLoRA — DSA Lakehouse SQL Assistant

![Python](https://img.shields.io/badge/python-3.11-blue)

This project prepares and evaluates a small instruction model that translates English questions into executable DuckDB SQL for the DSA Lakehouse gold star schema. It includes a synthetic warehouse, template-only dataset generation, execution validation, held-out test splitting, an execution-accuracy harness, and a free-GPU training notebook.

## Results

| Metric | Value |
|---|---|
| Synthetic dataset examples | 197 generated, 197 executable |
| Held-out test questions | 133 |
| Dropped invalid training pairs | 0 |
| Base-model execution accuracy | Not run yet |
| Tuned-model execution accuracy | Not run yet |
| Monthly project cost | €0 for local/CI components |

The base and tuned metrics are deliberately not claimed until model runs complete.

## Architecture

```mermaid
flowchart LR
  SCH[P1 gold schema] --> FIX[Synthetic DuckDB]
  FIX --> GEN[Template generator]
  GEN --> VAL[SQLGlot + DuckDB execution]
  VAL --> SPLIT[Train / val / held-out test]
  SPLIT --> TR[4-bit QLoRA on Kaggle/Colab]
  TR --> ADAPTER[LoRA adapter]
  SPLIT --> EV[Execution-accuracy eval]
  ADAPTER --> EV
  EV --> OUT[JSON + Markdown table]
```

## Quick start

Requires Python 3.11-3.13.

```bash
python -m pip install -e ".[dev]"
make fixture
make stats
make test
make lint
```

Train or evaluate with the optional extras:

```bash
python -m pip install -e ".[train,eval]"
# The user runs this notebook on Kaggle or Colab:
jupyter notebook notebooks/train_qlora_kaggle.ipynb
python -m t2s.eval --model Qwen/Qwen2.5-Coder-1.5B-Instruct --test data/test.jsonl --db fixtures/warehouse.duckdb --output results/eval.json
```

## Dataset and leakage policy

The fixture mirrors the P1 gold tables:

- `dim_platform`
- `dim_category`
- `dim_date`
- `fct_moderation_decision`
- `agg_daily_platform_category`
- `agg_automation_rate`

Training and validation use filter, aggregate, group-by, and join templates. The test split uses only held-out date-range and top-k template families. Every generated pair is parsed with SQLGlot and executed against read-only DuckDB before it is retained.

See [data/stats.md](data/stats.md) for observed split counts and template coverage.

## Key design decisions

- **Execution over string matching** because result correctness is the required metric.
- **Order-insensitive result comparison** unless the reference SQL contains `ORDER BY`.
- **Template-family leakage control** rather than random row/question splitting.
- **Read-only DuckDB execution** for validation and evaluation.
- **Qwen2.5-Coder-1.5B-Instruct** as the default base model: permissively licensed, small enough for free 4-bit training, and configurable in the notebook.

## Limitations

- P1 live warehouse integration is not required while the fixture is used.
- No base or tuned execution metrics are reported until a model run produces them.
- Optional paraphrasing and external API baselines require credentials and are not enabled by default.
- The CPU-only local environment can validate and smoke-test the pipeline but is not intended for the full 1.5B fine-tune.

## Data and licence

- Synthetic fixture data is generated locally.
- Gold schema follows the DSA Lakehouse Pipeline P1 model.
- The DSA source schema/data is licensed CC BY 4.0.
- Project code is MIT licensed.
