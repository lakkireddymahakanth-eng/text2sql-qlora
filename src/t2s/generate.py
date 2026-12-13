"""Template-based question/SQL dataset generator."""

from __future__ import annotations

from collections.abc import Iterable
from dataclasses import asdict, dataclass

PLATFORMS = ["TikTok", "YouTube", "Instagram", "Facebook"]
CATEGORIES = [
    "STATEMENT_CATEGORY_CONSUMER_INFORMATION",
    "STATEMENT_CATEGORY_DATA_PROTECTION_AND_PRIVACY_VIOLATIONS",
    "STATEMENT_CATEGORY_ILLEGAL_OR_HARMFUL_SPEECH",
    "STATEMENT_CATEGORY_SCAMS_AND_FRAUD",
]
VISIBILITIES = ["VISIBLE", "HIDDEN", "DELAYED"]
CONTENT_TYPES = ["VIDEO", "POST", "COMMENT"]


@dataclass(frozen=True)
class Example:
    question: str
    sql: str
    template: str
    split: str

    def to_dict(self) -> dict[str, str]:
        return asdict(self)


def _simple_filter_examples(split: str) -> list[Example]:
    examples: list[Example] = []
    for platform in PLATFORMS:
        examples.extend(
            [
                Example(
                    f"How many moderation decisions are from {platform}?",
                    "SELECT count(*) AS decision_count "
                    "FROM fct_moderation_decision f "
                    "JOIN dim_platform p ON p.platform_key = f.platform_key "
                    f"WHERE p.platform_name = '{platform}';",
                    "simple_platform_filter",
                    split,
                ),
                Example(
                    f"List decision ids for {platform}.",
                    "SELECT f.decision_id FROM fct_moderation_decision f "
                    "JOIN dim_platform p ON p.platform_key = f.platform_key "
                    f"WHERE p.platform_name = '{platform}' "
                    "ORDER BY f.decision_id;",
                    "simple_platform_list",
                    split,
                ),
            ]
        )
    for visibility in VISIBILITIES:
        examples.append(
            Example(
                f"How many decisions have {visibility.lower()} visibility?",
                "SELECT count(*) AS decision_count "
                "FROM fct_moderation_decision "
                f"WHERE decision_visibility = '{visibility}';",
                "simple_visibility_filter",
                split,
            )
        )
    return examples


def _aggregate_examples(split: str) -> list[Example]:
    examples = [
        Example(
            "What is the total number of moderation decisions?",
            "SELECT count(*) AS decision_count FROM fct_moderation_decision;",
            "aggregate_total",
            split,
        ),
        Example(
            "What is the average number of days to decision?",
            "SELECT avg(days_to_decision) AS average_days "
            "FROM fct_moderation_decision;",
            "aggregate_average",
            split,
        ),
        Example(
            "How many decisions were detected automatically?",
            "SELECT count(*) AS decision_count "
            "FROM fct_moderation_decision "
            "WHERE automated_detection = true;",
            "aggregate_auto_count",
            split,
        ),
    ]
    for content_type in CONTENT_TYPES:
        examples.append(
            Example(
                "What is the average days-to-decision for "
                f"{content_type.lower()} content?",
                "SELECT avg(days_to_decision) AS average_days "
                "FROM fct_moderation_decision "
                f"WHERE content_type = '{content_type}';",
                "aggregate_content_average",
                split,
            )
        )
    return examples


def _group_by_examples(split: str) -> list[Example]:
    examples = [
        Example(
            "Count moderation decisions by platform.",
            "SELECT p.platform_name, count(*) AS decision_count "
            "FROM fct_moderation_decision f "
            "JOIN dim_platform p ON p.platform_key = f.platform_key "
            "GROUP BY p.platform_name;",
            "group_platform",
            split,
        ),
        Example(
            "Count moderation decisions by category.",
            "SELECT c.category, count(*) AS decision_count "
            "FROM fct_moderation_decision f "
            "JOIN dim_category c ON c.category_key = f.category_key "
            "GROUP BY c.category;",
            "group_category",
            split,
        ),
        Example(
            "Show the automation rate by platform.",
            "SELECT p.platform_name, "
            "avg(CASE WHEN f.automated_detection THEN 1.0 ELSE 0.0 END) "
            "AS automation_rate "
            "FROM fct_moderation_decision f "
            "JOIN dim_platform p ON p.platform_key = f.platform_key "
            "GROUP BY p.platform_name;",
            "group_automation",
            split,
        ),
    ]
    for platform in PLATFORMS:
        examples.append(
            Example(
                f"Count {platform} decisions by visibility.",
                "SELECT decision_visibility, count(*) AS decision_count "
                "FROM fct_moderation_decision f "
                "JOIN dim_platform p ON p.platform_key = f.platform_key "
                f"WHERE p.platform_name = '{platform}' "
                "GROUP BY decision_visibility;",
                "group_visibility_platform",
                split,
            )
        )
    return examples


def _join_examples(split: str) -> list[Example]:
    examples: list[Example] = []
    for category in CATEGORIES:
        short_category = category.removeprefix("STATEMENT_CATEGORY_").lower()
        examples.append(
            Example(
                f"How many decisions belong to the {short_category} category?",
                "SELECT count(*) AS decision_count "
                "FROM fct_moderation_decision f "
                "JOIN dim_category c ON c.category_key = f.category_key "
                f"WHERE c.category = '{category}';",
                "join_category_filter",
                split,
            )
        )
    for platform in PLATFORMS:
        examples.append(
            Example(
                f"List decision ids and categories for {platform}.",
                "SELECT f.decision_id, c.category "
                "FROM fct_moderation_decision f "
                "JOIN dim_platform p ON p.platform_key = f.platform_key "
                "JOIN dim_category c ON c.category_key = f.category_key "
                f"WHERE p.platform_name = '{platform}' "
                "ORDER BY f.decision_id;",
                "join_platform_category",
                split,
            )
        )
    return examples


def _heldout_date_examples(split: str) -> list[Example]:
    examples: list[Example] = []
    for month in range(1, 4):
        examples.append(
            Example(
                f"How many decisions occurred in month {month} of 2025?",
                "SELECT count(*) AS decision_count "
                "FROM fct_moderation_decision "
                f"WHERE date_key >= '2025-{month:02}-01' "
                f"AND date_key < '2025-{month + 1:02}-01';",
                "heldout_date_range_month",
                split,
            )
        )
        examples.append(
            Example(
                "Show average days-to-decision for decisions in "
                f"month {month} of 2025.",
                "SELECT avg(days_to_decision) AS average_days "
                "FROM fct_moderation_decision "
                f"WHERE date_key >= '2025-{month:02}-01' "
                f"AND date_key < '2025-{month + 1:02}-01';",
                "heldout_date_range_average",
                split,
            )
        )
    return examples


def _heldout_topk_examples(split: str) -> list[Example]:
    examples = [
        Example(
            "Which platform has the most moderation decisions?",
            "SELECT p.platform_name, count(*) AS decision_count "
            "FROM fct_moderation_decision f "
            "JOIN dim_platform p ON p.platform_key = f.platform_key "
            "GROUP BY p.platform_name "
            "ORDER BY decision_count DESC "
            "LIMIT 1;",
            "heldout_top_platform",
            split,
        ),
        Example(
            "Which category has the most moderation decisions?",
            "SELECT c.category, count(*) AS decision_count "
            "FROM fct_moderation_decision f "
            "JOIN dim_category c ON c.category_key = f.category_key "
            "GROUP BY c.category "
            "ORDER BY decision_count DESC "
            "LIMIT 1;",
            "heldout_top_category",
            split,
        ),
        Example(
            "List the three decisions with the longest days to decision.",
            "SELECT decision_id, days_to_decision "
            "FROM fct_moderation_decision "
            "ORDER BY days_to_decision DESC, decision_id "
            "LIMIT 3;",
            "heldout_top_decisions",
            split,
        ),
    ]
    for platform in PLATFORMS:
        for limit in range(1, 6):
            examples.append(
                Example(
                    f"List the top {limit} decision ids for {platform} "
                    "by days to decision.",
                    "SELECT f.decision_id FROM fct_moderation_decision f "
                    "JOIN dim_platform p ON p.platform_key = f.platform_key "
                    f"WHERE p.platform_name = '{platform}' "
                    "ORDER BY f.days_to_decision DESC, f.decision_id "
                    f"LIMIT {limit};",
                    "heldout_topk_platform",
                    split,
                )
            )
    for category in CATEGORIES:
        short_category = category.removeprefix("STATEMENT_CATEGORY_").lower()
        examples.append(
            Example(
                f"List the three decisions in category {short_category}.",
                "SELECT f.decision_id FROM fct_moderation_decision f "
                "JOIN dim_category c ON c.category_key = f.category_key "
                f"WHERE c.category = '{category}' "
                "ORDER BY f.decision_id "
                "LIMIT 3;",
                "heldout_topk_category",
                split,
            )
        )
    for limit in range(1, 101):
        examples.append(
            Example(
                f"List the top {limit} decision ids by days to decision.",
                "SELECT decision_id FROM fct_moderation_decision "
                "ORDER BY days_to_decision DESC, decision_id "
                f"LIMIT {limit};",
                "heldout_topk_limit",
                split,
            )
        )
    return examples


def generate_examples() -> list[Example]:
    """Generate train, validation, and held-out test examples."""
    train = (
        _simple_filter_examples("train")
        + _aggregate_examples("train")
        + _group_by_examples("train")
        + _join_examples("train")
    )
    validation = (
        _simple_filter_examples("val")
        + _aggregate_examples("val")
        + _group_by_examples("val")
        + _join_examples("val")
    )
    test = _heldout_date_examples("test") + _heldout_topk_examples("test")
    return train + validation + test


def examples_by_split(examples: Iterable[Example]) -> dict[str, list[Example]]:
    """Partition examples by their declared split."""
    result: dict[str, list[Example]] = {"train": [], "val": [], "test": []}
    for example in examples:
        result[example.split].append(example)
    return result
