from pathlib import Path

from fixtures.make_fixture_db import build_database
from t2s.dataset import build_dataset, render_stats


def test_dataset_validation_writes_all_splits(tmp_path: Path) -> None:
    db_path = build_database(tmp_path / "warehouse.duckdb")
    output = tmp_path / "data"
    stats = build_dataset(output, db_path)

    assert stats["dropped"] == 0
    assert stats["valid"] >= 100
    assert (output / "train.jsonl").exists()
    assert (output / "val.jsonl").exists()
    assert (output / "test.jsonl").exists()

    markdown = render_stats(stats)
    assert "heldout_date_range_month" in markdown
    assert "Leakage policy" in markdown
