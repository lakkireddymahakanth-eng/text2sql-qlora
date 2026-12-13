"""Build a tiny synthetic DuckDB warehouse matching the P1 gold schema."""

from pathlib import Path

import duckdb

PLATFORM_NAMES = ["TikTok", "YouTube", "Instagram", "Facebook"]
CATEGORIES = [
    "STATEMENT_CATEGORY_CONSUMER_INFORMATION",
    "STATEMENT_CATEGORY_DATA_PROTECTION_AND_PRIVACY_VIOLATIONS",
    "STATEMENT_CATEGORY_ILLEGAL_OR_HARMFUL_SPEECH",
    "STATEMENT_CATEGORY_SCAMS_AND_FRAUD",
]
VISIBILITIES = ["VISIBLE", "HIDDEN", "DELAYED"]
CONTENT_TYPES = ["VIDEO", "POST", "COMMENT"]


def build_database(path: str | Path) -> Path:
    """Create the synthetic warehouse and return its path."""
    output = Path(path)
    output.parent.mkdir(parents=True, exist_ok=True)
    connection = duckdb.connect(str(output))
    connection.execute("DROP TABLE IF EXISTS agg_automation_rate")
    connection.execute("DROP TABLE IF EXISTS agg_daily_platform_category")
    connection.execute("DROP TABLE IF EXISTS fct_moderation_decision")
    connection.execute("DROP TABLE IF EXISTS dim_date")
    connection.execute("DROP TABLE IF EXISTS dim_category")
    connection.execute("DROP TABLE IF EXISTS dim_platform")

    connection.execute(
        """
        CREATE TABLE dim_platform (
            platform_key VARCHAR PRIMARY KEY,
            platform_name VARCHAR NOT NULL
        )
        """
    )
    connection.execute(
        """
        CREATE TABLE dim_category (
            category_key VARCHAR PRIMARY KEY,
            category VARCHAR NOT NULL
        )
        """
    )
    connection.execute(
        """
        CREATE TABLE dim_date (
            date_key DATE PRIMARY KEY,
            year INTEGER,
            month INTEGER,
            day INTEGER
        )
        """
    )
    connection.execute(
        """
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
        )
        """
    )

    for index, name in enumerate(PLATFORM_NAMES, start=1):
        connection.execute(
            "INSERT INTO dim_platform VALUES (?, ?)",
            [f"P{index:03}", name],
        )
    for index, category in enumerate(CATEGORIES, start=1):
        connection.execute(
            "INSERT INTO dim_category VALUES (?, ?)",
            [f"C{index:03}", category],
        )
    for month in range(1, 4):
        for day in (5, 12, 20):
            date_key = f"2025-{month:02}-{day:02}"
            connection.execute(
                "INSERT INTO dim_date VALUES (?, ?, ?, ?)",
                [date_key, 2025, month, day],
            )

    decision_index = 0
    for month in range(1, 4):
        for day in (5, 12, 20):
            date_key = f"2025-{month:02}-{day:02}"
            for platform_index in range(1, 5):
                for category_index in range(1, 5):
                    if (platform_index + category_index + month + day) % 5 == 0:
                        continue
                    decision_index += 1
                    automated_detection = (decision_index % 3) != 0
                    automated_decision = (decision_index % 2) == 0
                    visibility = VISIBILITIES[decision_index % len(VISIBILITIES)]
                    content_type = CONTENT_TYPES[decision_index % len(CONTENT_TYPES)]
                    territorial_count = 1 + (decision_index % 4)
                    days_to_decision = 1 + (decision_index % 12)
                    connection.execute(
                        """
                        INSERT INTO fct_moderation_decision
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                        """,
                        [
                            f"D{decision_index:04}",
                            date_key,
                            f"P{platform_index:03}",
                            f"C{category_index:03}",
                            visibility,
                            automated_detection,
                            automated_decision,
                            content_type,
                            territorial_count,
                            days_to_decision,
                        ],
                    )

    connection.execute(
        """
        CREATE TABLE agg_daily_platform_category AS
        SELECT date_key, platform_key, category_key,
               count(*) AS decision_count,
               avg(CASE WHEN automated_detection THEN 1.0 ELSE 0.0 END)
                   AS automation_rate
        FROM fct_moderation_decision
        GROUP BY 1, 2, 3
        """
    )
    connection.execute(
        """
        CREATE TABLE agg_automation_rate AS
        SELECT platform_key,
               avg(CASE WHEN automated_detection THEN 1.0 ELSE 0.0 END)
                   AS automation_rate,
               count(*) AS decision_count
        FROM fct_moderation_decision
        GROUP BY 1
        """
    )
    connection.close()
    return output


if __name__ == "__main__":
    print(build_database(Path(__file__).with_name("warehouse.duckdb")))
