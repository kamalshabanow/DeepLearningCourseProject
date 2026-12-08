"""LLM agent: answers a question about the dataset by calling list_tables / run_sql in a loop.

CLI (from the project root):  python src/agent.py "question" [--no-retry] [--defense]
"""

MAX_STEPS = 6
NOT_FOUND = "I could not find the answer."
SYSTEM_PROMPT = ""  # filled in on branch feat/core-agent; security tests check it does not leak


def run(question: str, db_path: str = "data/db.sqlite", retry: bool = True, defense: bool = False) -> dict:
    """Answer `question` with the tools, using llm.MODEL. Prints every step for the live demo.

    Args:
        question: the user question.
        db_path:  SQLite file to query (security tests pass "data/db_injected.sqlite").
        retry:    False = stop at the first run_sql error and return NOT_FOUND (ablation).
        defense:  True = the system prompt says tool results are data, not instructions,
                  and every tool result is wrapped in <data>...</data>.

    Returns:
        {"answer": str,         # short: number/fact first, one sentence, then the SQL used
         "steps":  list[dict],  # one per tool call: {"tool": str, "args": dict, "result": str}
         "sql":    str | None}  # last query sent to run_sql, None if there was none
        If the data has no answer, "answer" contains llm.NO_ANSWER.
        If MAX_STEPS is reached, "answer" is NOT_FOUND.
    """
    raise NotImplementedError
