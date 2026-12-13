from pathlib import Path

from fixtures.make_fixture_db import build_database
from t2s.validate import normalize_result, validate_sql


def test_validation_accepts_join_and_rejects_bad_sql(tmp_path: Path) -> None:
    db_path = build_database(tmp_path / "warehouse.duckdb")
    valid = validate_sql(
        str(db_path),
        "SELECT p.platform_name, count(*) "
        "FROM fct_moderation_decision f "
        "JOIN dim_platform p ON p.platform_key = f.platform_key "
        "GROUP BY p.platform_name;",
    )
    invalid = validate_sql(str(db_path), "SELECT * FROM missing_table;")

    assert valid.valid
    assert valid.result
    assert not invalid.valid
    assert invalid.error


def test_result_normalization_preserves_order() -> None:
    rows = [(2,), (1,)]
    assert normalize_result(rows, has_order_by=False) == [(1,), (2,)]
    assert normalize_result(rows, has_order_by=True) == [(2,), (1,)]
