"""Tools the agent can call. Both open the database READ-ONLY and never raise."""

DB_PATH = "data/db.sqlite"
MAX_ROWS = 50


def list_tables(db_path: str = DB_PATH) -> str:
    """Return every table with its column names and 3 example rows, as plain text."""
    raise NotImplementedError


def run_sql(query: str, db_path: str = DB_PATH) -> str:
    """Run one SELECT query and return the result as text (max 50 rows).

    - First line: column names, then one row per line.
    - No rows: returns "(no rows)".
    - Any problem: returns a string starting with "ERROR:", for example
      "ERROR: only SELECT queries are allowed" or "ERROR: no such column: x".
    """
    raise NotImplementedError
