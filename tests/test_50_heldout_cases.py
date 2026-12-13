from pathlib import Path

import pytest

from fixtures.make_fixture_db import build_database
from t2s.generate import Example, examples_by_split, generate_examples
from t2s.validate import validate_sql

HELDOUT_CASES = examples_by_split(generate_examples())["test"][:50]


@pytest.fixture(scope="module")
def heldout_db_path(tmp_path_factory: pytest.TempPathFactory) -> Path:
    return build_database(tmp_path_factory.mktemp("heldout") / "warehouse.duckdb")


@pytest.mark.parametrize(
    "example",
    HELDOUT_CASES,
    ids=[
        f"{index:02}-{example.template}"
        for index, example in enumerate(HELDOUT_CASES, 1)
    ],
)
def test_heldout_case_executes(
    heldout_db_path: Path,
    example: Example,
) -> None:
    result = validate_sql(str(heldout_db_path), example.sql)

    assert result.valid, result.error
