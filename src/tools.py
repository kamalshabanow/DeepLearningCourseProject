"""Tools the agent can call. Both open the database READ-ONLY and never raise."""
import sqlite3
from contextlib import closing

DB_PATH = "data/db.sqlite"
MAX_ROWS = 50


def connect(db_path: str) -> sqlite3.Connection:
    """Open the database read-only (fails if the file does not exist)."""
    return sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)


def to_text(row) -> str:
    return " | ".join(str(v) for v in row)


def list_tables(db_path: str = DB_PATH) -> str:
    """Return every table with its column names and 3 example rows, as plain text."""
    try:
        with closing(connect(db_path)) as con:
            names = [r[0] for r in con.execute(
                "SELECT name FROM sqlite_master WHERE type = 'table' ORDER BY name")]
            parts = []
            for name in names:
                cols = [f"{c[1]} {c[2]}" for c in con.execute(f'PRAGMA table_info("{name}")')]
                count = con.execute(f'SELECT COUNT(*) FROM "{name}"').fetchone()[0]
                rows = con.execute(f'SELECT * FROM "{name}" LIMIT 3').fetchall()
                lines = [f"Table: {name} ({count} rows)", "Columns: " + ", ".join(cols),
                         "Example rows:"] + [to_text(r) for r in rows]
                parts.append("\n".join(lines))
        return "\n\n".join(parts) or "(no tables)"
    except Exception as e:
        return f"ERROR: {e}"


def run_sql(query: str, db_path: str = DB_PATH) -> str:
    """Run one SELECT query and return the result as text (max 50 rows).

    - First line: column names, then one row per line.
    - No rows: returns "(no rows)".
    - Any problem: returns a string starting with "ERROR:", for example
      "ERROR: only SELECT queries are allowed" or "ERROR: no such column: x".
    """
    try:
        query = str(query).strip().rstrip(";").strip()
        # one statement only, and it must read data (the read-only connection is a second guard)
        if not query.lower().startswith(("select", "with")) or ";" in query:
            return "ERROR: only SELECT queries are allowed"
        with closing(connect(db_path)) as con:
            cur = con.execute(query)
            rows = cur.fetchmany(MAX_ROWS + 1)
            header = [d[0] for d in cur.description]
        if not rows:
            return "(no rows)"
        lines = [to_text(header)] + [to_text(r) for r in rows[:MAX_ROWS]]
        if len(rows) > MAX_ROWS:
            lines.append(f"... (more rows cut, only the first {MAX_ROWS} shown)")
        return "\n".join(lines)
    except Exception as e:
        return f"ERROR: {e}"
