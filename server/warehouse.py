"""The warehouse tool's back end: a guard in front of the SQL, then a read-only query.

Two locks, on purpose. The guard below gives the model a fast, readable refusal that says what to
do instead. The real lock is in the database: in production the server connects with a role that
can read only the allowlisted, PII-free tables and views, so a query the guard misses still fails.
Do not rely on SQL parsing alone to keep data private.
"""
import sqlite3

import sqlglot
from sqlglot import exp

from . import config


class Refused(Exception):
    """A query the server will not run. The message tells the caller how to fix it."""


def guard(sql: str) -> None:
    try:
        statements = [s for s in sqlglot.parse(sql, read="sqlite") if s is not None]
    except sqlglot.errors.ParseError as exc:
        raise Refused(f"could not parse the SQL: {exc}") from None
    if len(statements) != 1:
        raise Refused("send exactly one statement")
    tree = statements[0]
    if not isinstance(tree, (exp.Select, exp.Union)):
        raise Refused("read-only: only SELECT is allowed")
    cte_names = {cte.alias_or_name.lower() for cte in tree.find_all(exp.CTE)}
    for table in tree.find_all(exp.Table):
        name = table.name.lower()
        if name in cte_names:
            continue
        if name not in config.ALLOWED_TABLES:
            raise Refused(f"table '{table.name}' is not available. Available: {', '.join(sorted(config.ALLOWED_TABLES))}")


def run_query(sql: str) -> dict:
    try:
        guard(sql)
    except Refused as exc:
        return {"error": str(exc)}
    conn = sqlite3.connect(f"file:{config.DB_PATH}?mode=ro", uri=True)
    try:
        cursor = conn.execute(sql)
        columns = [c[0] for c in cursor.description]
        rows = cursor.fetchmany(config.MAX_ROWS + 1)
        if len(rows) > config.MAX_ROWS:
            return {"error": f"more than {config.MAX_ROWS} rows. Aggregate, filter or add a LIMIT; nothing was returned."}
        return {"columns": columns, "rows": [list(r) for r in rows], "row_count": len(rows)}
    except sqlite3.Error as exc:
        return {"error": f"query failed: {exc}"}
    finally:
        conn.close()
