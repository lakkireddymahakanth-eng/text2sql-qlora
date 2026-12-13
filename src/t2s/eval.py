"""Execution-accuracy evaluation harness."""

from __future__ import annotations

import argparse
import json
import logging
from collections.abc import Iterable
from pathlib import Path
from typing import Any

import sqlglot

from t2s.prompt import build_prompt, extract_sql
from t2s.validate import normalize_result, validate_sql

LOGGER = logging.getLogger(__name__)


def read_jsonl(path: str | Path) -> list[dict[str, Any]]:
    """Read a JSON Lines test file."""
    records: list[dict[str, Any]] = []
    with Path(path).open("r", encoding="utf-8") as handle:
        for line in handle:
            if line.strip():
                records.append(json.loads(line))
    return records


def load_model(model_id: str) -> tuple[Any, Any]:
    """Load a causal language model and tokenizer."""
    try:
        import torch
        from transformers import AutoModelForCausalLM, AutoTokenizer
    except ImportError as exc:
        raise RuntimeError(
            "Evaluation dependencies are missing. Install with pip install -e '.[eval]'"
        ) from exc

    tokenizer = AutoTokenizer.from_pretrained(model_id)
    model = AutoModelForCausalLM.from_pretrained(
        model_id,
        torch_dtype=torch.float32,
        device_map="cpu",
    )
    model.eval()
    return model, tokenizer


def generate_sql(model: Any, tokenizer: Any, question: str) -> str:
    """Generate and extract SQL for one question."""
    prompt = build_prompt(question)
    inputs = tokenizer(prompt, return_tensors="pt")
    inputs = {key: value.to(model.device) for key, value in inputs.items()}
    output_ids = model.generate(
        **inputs,
        max_new_tokens=256,
        do_sample=False,
        eos_token_id=tokenizer.eos_token_id,
        pad_token_id=tokenizer.pad_token_id or tokenizer.eos_token_id,
    )
    generated = tokenizer.decode(
        output_ids[0][inputs["input_ids"].shape[1] :],
        skip_special_tokens=True,
    )
    return extract_sql(generated)


def result_matches(
    sql: str, expected: list[tuple[Any, ...]], actual: list[tuple[Any, ...]]
) -> bool:
    """Compare execution results, preserving ORDER BY semantics."""
    parsed = sqlglot.parse_one(sql, dialect="duckdb")
    has_order_by = parsed.args.get("order") is not None
    return normalize_result(expected, has_order_by=has_order_by) == normalize_result(
        actual,
        has_order_by=has_order_by,
    )


def evaluate_model(
    model_id: str,
    test_records: Iterable[dict[str, Any]],
    db_path: str,
    *,
    model: Any = None,
    tokenizer: Any = None,
) -> dict[str, Any]:
    """Evaluate a model or adapter over held-out test records."""
    if model is None or tokenizer is None:
        model, tokenizer = load_model(model_id)

    records = list(test_records)
    correct = 0
    failures: list[dict[str, Any]] = []
    for record in records:
        generated_sql = generate_sql(model, tokenizer, record["question"])
        expected_validation = validate_sql(db_path, record["sql"])
        actual_validation = validate_sql(db_path, generated_sql)
        if (
            expected_validation.valid
            and actual_validation.valid
            and result_matches(
                record["sql"], expected_validation.result, actual_validation.result
            )
        ):
            correct += 1
        else:
            failures.append(
                {
                    "question": record["question"],
                    "reference_sql": record["sql"],
                    "generated_sql": generated_sql,
                    "template": record["template"],
                    "error": actual_validation.error,
                }
            )

    total = len(records)
    return {
        "model": model_id,
        "total": total,
        "correct": correct,
        "execution_accuracy": round(correct / total, 4) if total else None,
        "failures": failures,
    }


def render_markdown(results: list[dict[str, Any]]) -> str:
    """Render a Markdown comparison table."""
    lines = [
        "# Evaluation results",
        "",
        "| Model | Execution accuracy | Correct / Total |",
        "|---|---:|---:|",
    ]
    for result in results:
        accuracy = (
            f"{result['execution_accuracy']:.2%}"
            if result["execution_accuracy"] is not None
            else "Not run"
        )
        lines.append(
            f"| {result['model']} | {accuracy} | "
            f"{result['correct']} / {result['total']} |"
        )
    return "\n".join(lines) + "\n"


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--model", action="append", default=[], help="Base/tuned model ID or adapter"
    )
    parser.add_argument("--test", default="data/test.jsonl")
    parser.add_argument("--db", default="fixtures/warehouse.duckdb")
    parser.add_argument("--output", default="results/eval.json")
    parser.add_argument("--markdown", default="results/eval.md")
    args = parser.parse_args()

    test_records = read_jsonl(args.test)
    results: list[dict[str, Any]] = []
    for model_id in args.model:
        LOGGER.info("Evaluating %s", model_id)
        results.append(evaluate_model(model_id, test_records, args.db))

    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "test_questions": len(test_records),
        "database": str(args.db),
        "metric": "execution_accuracy",
        "order_semantics": "order-insensitive unless SQL contains ORDER BY",
        "models": results,
    }
    output.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    Path(args.markdown).write_text(render_markdown(results), encoding="utf-8")
    print(json.dumps(payload, indent=2))


if __name__ == "__main__":
    main()
