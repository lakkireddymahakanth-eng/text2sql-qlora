"""Gold-schema rendering for prompts."""

from pathlib import Path

GOLD_SCHEMA_DDL = """CREATE TABLE dim_platform (
  platform_key VARCHAR PRIMARY KEY,
  platform_name VARCHAR NOT NULL
);
CREATE TABLE dim_category (
  category_key VARCHAR PRIMARY KEY,
  category VARCHAR NOT NULL
);
CREATE TABLE dim_date (
  date_key DATE PRIMARY KEY,
  year INTEGER,
  month INTEGER,
  day INTEGER
);
CREATE TABLE fct_moderation_decision (
  decision_id VARCHAR PRIMARY KEY,
  date_key DATE,
  platform_key VARCHAR,
  category_key VARCHAR,
  decision_visibility VARCHAR,
  automated_detection BOOLEAN,
  automated_decision BOOLEAN,
  content_type VARCHAR,
  territorial_scope_count INTEGER,
  days_to_decision INTEGER
);
CREATE TABLE agg_daily_platform_category (
  date_key DATE,
  platform_key VARCHAR,
  category_key VARCHAR,
  decision_count INTEGER,
  automation_rate DOUBLE
);
CREATE TABLE agg_automation_rate (
  platform_key VARCHAR,
  automation_rate DOUBLE,
  decision_count INTEGER
);"""


def render_schema(path: str | Path | None = None) -> str:
    """Return a compact DDL string, optionally checked against a DuckDB file."""
    if path is not None:
        import duckdb

        connection = duckdb.connect(str(path), read_only=True)
        names = connection.execute(
            "SELECT table_name FROM information_schema.tables "
            "WHERE table_schema = 'main' ORDER BY table_name"
        ).fetchall()
        connection.close()
        if not names:
            raise ValueError(f"No tables found in {path}")
    return GOLD_SCHEMA_DDL
