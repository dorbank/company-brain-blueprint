"""A stand-in for a CRM. Its contacts are returned as they are.

That is a decision, not an omission. These are the company's own business contacts: the company
decides why and how they are used (it is the controller of that data). The learner data in the
warehouse and the logs belongs to the customers' employees and is handled on the customers' behalf
(the company is a processor), so it is held back or masked. Decide this per system, with whoever
owns privacy, before you connect it.
"""
import sqlite3

from . import config


def contacts(account: str) -> dict:
    conn = sqlite3.connect(f"file:{config.DB_PATH}?mode=ro", uri=True)
    try:
        rows = conn.execute(
            "SELECT account, name, title, work_email FROM crm_contacts WHERE lower(account) LIKE ? ORDER BY account, name",
            (f"%{account.lower()}%",)).fetchall()
        return {"contacts": [dict(zip(("account", "name", "title", "work_email"), r)) for r in rows], "count": len(rows)}
    finally:
        conn.close()
