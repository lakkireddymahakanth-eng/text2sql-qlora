from pathlib import Path

import duckdb

from fixtures.make_fixture_db import build_database


def test_fixture_build_and_join(tmp_path: Path) -> None:
    db_path = build_database(tmp_path / "warehouse.duckdb")
    connection = duckdb.connect(str(db_path), read_only=True)
    tables = {
        row[0]
        for row in connection.execute(
            "SELECT table_name FROM information_schema.tables "
            "WHERE table_schema = 'main'"
        ).fetchall()
    }
    assert {
        "dim_platform",
        "dim_category",
        "dim_date",
        "fct_moderation_decision",
        "agg_daily_platform_category",
        "agg_automation_rate",
    }.issubset(tables)

    result = connection.execute(
        """
        SELECT p.platform_name, count(*) AS decision_count
        FROM fct_moderation_decision f
        JOIN dim_platform p ON p.platform_key = f.platform_key
        GROUP BY p.platform_name
        """
    ).fetchall()
    connection.close()
    assert len(result) == 4
    assert sum(row[1] for row in result) > 0
