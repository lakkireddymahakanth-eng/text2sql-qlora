"""SQL parsing and execution validation."""

from __future__ import annotations

import signal
from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

import duckdb
import sqlglot


@dataclass(frozen=True)
class ValidationResult:
    valid: bool
    error: str | None = None
    result: Any = None


def timeout(seconds: float) -> Callable[[Callable[..., Any]], Callable[..., Any]]:
    """Apply a Unix-compatible query timeout decorator."""

    def decorator(function: Callable[..., Any]) -> Callable[..., Any]:
        def wrapper(*args: Any, **kwargs: Any) -> Any:
            if not hasattr(signal, "SIGALRM"):
                return function(*args, **kwargs)

            def handle_timeout(_signum: int, _frame: Any) -> None:
                raise TimeoutError(f"query exceeded {seconds:g}s")

            previous = signal.signal(signal.SIGALRM, handle_timeout)
            signal.setitimer(signal.ITIMER_REAL, seconds)
            try:
                return function(*args, **kwargs)
            finally:
                signal.setitimer(signal.ITIMER_REAL, 0)
                signal.signal(signal.SIGALRM, previous)

        return wrapper

    return decorator


@timeout(2.0)
def execute_read_only(db_path: str, sql: str) -> list[tuple[Any, ...]]:
    """Execute SQL against a read-only DuckDB connection."""
    connection = duckdb.connect(db_path, read_only=True)
    try:
        return connection.execute(sql).fetchall()
    finally:
        connection.close()


def validate_sql(db_path: str, sql: str) -> ValidationResult:
    """Parse, execute, and validate a SQL string."""
    try:
        parsed = sqlglot.parse(sql, dialect="duckdb")
        if not parsed or any(statement is None for statement in parsed):
            return ValidationResult(False, "empty or invalid SQL")
        if not all(statement for statement in parsed):
            return ValidationResult(False, "empty statement")
        result = execute_read_only(db_path, sql)
        return ValidationResult(True, result=result)
    except Exception as exc:
        return ValidationResult(False, f"{type(exc).__name__}: {exc}")


def normalize_result(
    rows: list[tuple[Any, ...]],
    *,
    has_order_by: bool,
) -> list[tuple[Any, ...]]:
    """Normalize result sets for execution-accuracy comparison."""
    normalized = [tuple(row) for row in rows]
    if has_order_by:
        return normalized
    return sorted(normalized, key=repr)
