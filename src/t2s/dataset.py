"""Dataset generation, execution validation, and split statistics."""

from __future__ import annotations

import argparse
import json
import logging
from collections import Counter
from pathlib import Path

from t2s.generate import Example, examples_by_split, generate_examples
from t2s.prompt import build_prompt
from t2s.validate import validate_sql

LOGGER = logging.getLogger(__name__)


def write_jsonl(path: Path, examples: list[Example]) -> None:
    """Write examples as JSON Lines."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as handle:
        for example in examples:
            record = example.to_dict()
            record["text"] = build_prompt(example.question)
            handle.write(json.dumps(record, ensure_ascii=False) + "\n")


def build_dataset(output_dir: str | Path, db_path: str | Path) -> dict[str, object]:
    """Validate all examples, drop invalid SQL, and write split JSONL files."""
    output = Path(output_dir)
    output.mkdir(parents=True, exist_ok=True)
    split_examples = examples_by_split(generate_examples())
    counts: dict[str, int] = {}
    dropped: dict[str, int] = {}
    template_coverage: Counter[str] = Counter()

    for split, examples in split_examples.items():
        valid: list[Example] = []
        invalid_count = 0
        for example in examples:
            result = validate_sql(str(db_path), example.sql)
            if result.valid:
                valid.append(example)
                template_coverage[example.template] += 1
            else:
                invalid_count += 1
                LOGGER.warning(
                    "Dropped %s/%s: %s", split, example.template, result.error
                )
        counts[split] = len(valid)
        dropped[split] = invalid_count
        write_jsonl(output / f"{split}.jsonl", valid)

    total_generated = sum(map(len, split_examples.values()))
    total_valid = sum(counts.values())
    stats = {
        "generated": total_generated,
        "valid": total_valid,
        "dropped": total_generated - total_valid,
        "counts": counts,
        "dropped_by_split": dropped,
        "drop_percent": round(
            100 * (total_generated - total_valid) / total_generated, 2
        ),
        "template_coverage": dict(sorted(template_coverage.items())),
    }
    (output / "stats.json").write_text(json.dumps(stats, indent=2), encoding="utf-8")
    return stats


def render_stats(stats: dict[str, object]) -> str:
    """Render data/stats.md content."""
    counts = stats["counts"]
    dropped = stats["dropped_by_split"]
    coverage = stats["template_coverage"]
    lines = [
        "# Dataset statistics",
        "",
        "| Split | Valid examples | Dropped |",
        "|---|---:|---:|",
    ]
    for split in ("train", "val", "test"):
        lines.append(f"| {split} | {counts[split]} | {dropped[split]} |")
    lines.extend(
        [
            "",
            f"Generated: {stats['generated']}",
            f"Valid: {stats['valid']}",
            f"Dropped: {stats['dropped']} ({stats['drop_percent']}%)",
            "",
            "## Template coverage",
            "",
            "| Template | Valid examples |",
            "|---|---:|",
        ]
    )
    for template, count in coverage.items():
        lines.append(f"| {template} | {count} |")
    lines.extend(
        [
            "",
            "## Leakage policy",
            "",
            "Training and validation use filter, aggregate, group-by, "
            "and join families.",
            "The test split exclusively uses held-out date-range and top-k "
            "template families.",
        ]
    )
    return "\n".join(lines) + "\n"


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", default="data")
    parser.add_argument("--db", default="fixtures/warehouse.duckdb")
    parser.add_argument("--write-stats", action="store_true")
    args = parser.parse_args()

    stats = build_dataset(args.output, args.db)
    if args.write_stats:
        Path(args.output).mkdir(parents=True, exist_ok=True)
        (Path(args.output) / "stats.md").write_text(
            render_stats(stats),
            encoding="utf-8",
        )
    print(json.dumps(stats, indent=2))


if __name__ == "__main__":
    main()
