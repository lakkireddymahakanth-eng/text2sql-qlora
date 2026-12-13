# Decisions

## Chose template-family splitting over random splitting

The held-out test split uses date-range and top-k families that do not occur in training or validation. This prevents memorized template wording and SQL structure from inflating execution accuracy.

Trade-off: the test set is narrower than a fully paraphrased public dataset.

## Chose execution accuracy over exact SQL matching

Pairs are valid only if SQLGlot parses them and DuckDB executes them. Evaluation compares result sets, with order ignored unless `ORDER BY` is present.

Trade-off: semantically equivalent SQL that produces the same result set is accepted.

## Chose Qwen2.5-Coder-1.5B-Instruct as the default training model

It is a compact permissively licensed instruct model suitable for a 4-bit LoRA run on free T4/P100 notebooks.

Trade-off: model selection must be confirmed against the final licence and Hugging Face availability before publishing an adapter.

## Chose a synthetic fixture until P1 is populated

The fixture has the P1 gold star schema and deterministic synthetic rows, allowing CPU validation and CI without external credentials.

Trade-off: fixture performance cannot estimate live DSA warehouse performance.
