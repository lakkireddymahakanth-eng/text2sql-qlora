from t2s.prompt import build_prompt, extract_sql


def test_prompt_and_sql_extraction() -> None:
    prompt = build_prompt("How many decisions are there?")
    assert "DuckDB SQL" in prompt
    assert "How many decisions are there?" in prompt
    assert extract_sql(
        "```sql\nSELECT count(*) FROM fct_moderation_decision;\n```"
    ) == ("SELECT count(*) FROM fct_moderation_decision;")
