# Text-to-SQL QLoRA DSA Adapter

## Intended use

Translates English analytical questions into DuckDB SQL over the synthetic DSA Lakehouse gold schema.

## Base model

- Model: `Qwen/Qwen2.5-Coder-1.5B-Instruct`
- Training method: 4-bit QLoRA
- LoRA rank: 16
- Maximum sequence length: 1024

## Data

- Synthetic template-generated question/SQL pairs
- Train and validation families: filter, aggregate, group-by, join
- Held-out test families: date range, top-k
- Every pair is parsed and executed against a synthetic DuckDB fixture before use

## Training

No training run has been claimed yet. Run the Kaggle/Colab notebook and replace this section with observed hyperparameters, cost, time, hardware, and seed.

## Evaluation

No base or tuned metrics are claimed yet. Use:

```bash
python -m t2s.eval --model <base-or-adapter-id> --test data/test.jsonl --db fixtures/warehouse.duckdb --output results/eval.json
```

Execution accuracy compares result sets, ignoring order unless `ORDER BY` is present.

## Limitations

- Synthetic fixture only; live P1 integration is not established.
- 133 held-out template questions provide a focused benchmark, not broad real-world coverage.
- SQL generation can be syntactically invalid or semantically incorrect.

## Licences

- Base-model licence must be verified on the Hugging Face model card before publication.
- Synthetic fixture data is project-generated.
- DSA source data is CC BY 4.0.
