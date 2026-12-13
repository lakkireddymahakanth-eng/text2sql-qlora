"""Minimal command-line entry point."""

from __future__ import annotations

import argparse

from fixtures.make_fixture_db import build_database
from t2s.dataset import build_dataset
from t2s.schema import render_schema


def main() -> None:
    parser = argparse.ArgumentParser(prog="t2s")
    subparsers = parser.add_subparsers(dest="command", required=True)
    subparsers.add_parser("fixture")
    subparsers.add_parser("stats")
    subparsers.add_parser("schema")
    args = parser.parse_args()

    if args.command == "fixture":
        print(build_database("fixtures/warehouse.duckdb"))
    elif args.command == "stats":
        print(build_dataset("data", "fixtures/warehouse.duckdb"))
    else:
        print(render_schema())
