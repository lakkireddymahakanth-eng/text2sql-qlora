.PHONY: install lint test run stats eval fixture

install:
	python -m pip install -e ".[dev]"

lint:
	python -m ruff check src fixtures tests
	python -m ruff format --check src fixtures tests

test:
	python -m pytest

run:
	python -m t2s.dataset --output data

stats:
	python -m t2s.dataset --output data --write-stats

eval:
	python -m t2s.eval --model Qwen/Qwen2.5-Coder-1.5B-Instruct --test data/test.jsonl --db fixtures/warehouse.duckdb --output results/eval.json

fixture:
	python fixtures/make_fixture_db.py

