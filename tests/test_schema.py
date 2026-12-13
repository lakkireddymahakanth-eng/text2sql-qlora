from t2s.schema import GOLD_SCHEMA_DDL, render_schema


def test_schema_contains_gold_tables() -> None:
    rendered = render_schema()
    assert rendered == GOLD_SCHEMA_DDL
    for table in (
        "dim_platform",
        "dim_category",
        "dim_date",
        "fct_moderation_decision",
        "agg_daily_platform_category",
        "agg_automation_rate",
    ):
        assert table in rendered
