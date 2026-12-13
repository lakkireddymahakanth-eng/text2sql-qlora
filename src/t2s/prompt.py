"""Prompt construction for text-to-SQL generation and evaluation."""

from t2s.schema import GOLD_SCHEMA_DDL


def build_prompt(question: str, schema: str = GOLD_SCHEMA_DDL) -> str:
    """Build a plain instruction prompt for an Instruct model."""
    return (
        "You are a DuckDB SQL assistant. Use only the provided schema. "
        "Return one SQL query and no explanation.\n\n"
        f"Schema:\n{schema}\n\n"
        f"Question: {question}\nSQL:"
    )


def extract_sql(raw_output: str) -> str:
    """Extract a likely SQL block from model output."""
    text = raw_output.strip()
    if "```" in text:
        blocks = [block.strip() for block in text.split("```") if block.strip()]
        for block in blocks:
            if block.lower().startswith("sql"):
                block = block[3:].strip()
            if any(keyword in block.upper() for keyword in ("SELECT", "WITH")):
                return block.rstrip(";").strip() + ";"
    first_select = text.upper().find("SELECT")
    first_with = text.upper().find("WITH")
    starts = [index for index in (first_select, first_with) if index >= 0]
    if starts:
        text = text[min(starts) :].strip()
    if ";" in text:
        text = text.split(";", 1)[0].strip()
    return text.rstrip() + (";" if text else "")
