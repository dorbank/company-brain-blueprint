"""Builds the demo database: an invented company, 'Acme', that sells online courses to companies.

Every customer, person, address and number here is made up. The shape is what matters:
  enrollments_raw        the source table. Holds learner name and e-mail. NOT exposed.
  enrollments_pii_free   a view over it without the personal columns (has_email replaces the address).
  monthly_completion     an aggregate, so common questions cost one small query and leave no room
                         for the model to get the arithmetic wrong.
  customers              a small lookup table with nothing personal in it, exposed as it is.
  crm_contacts           the company's own business contacts (read by the CRM tool, not by SQL).
"""
import random
import sqlite3

from . import config

MONTHS = ["2026-06", "2026-07", "2026-08", "2026-09", "2026-10", "2026-11"]
CUSTOMERS = [(1, "Northwind", "Retail"), (2, "Bluebird", "Logistics"), (3, "Fernhill", "Healthcare"),
             (4, "Kitewell", "Software"), (5, "Larkspur", "Hospitality")]
CATEGORIES = ["Compliance", "Leadership", "Data skills", "Onboarding"]
FIRST = ["Dana", "Omer", "Noa", "Yael", "Ido", "Tamar", "Lior", "Maya"]
LAST = ["Levi", "Cohen", "Mizrahi", "Peretz", "Biton", "Katz"]


def build(path=None) -> None:
    path = path or config.DB_PATH
    rng = random.Random(7)
    conn = sqlite3.connect(path)
    conn.executescript("""
        DROP VIEW IF EXISTS enrollments_pii_free;
        DROP TABLE IF EXISTS enrollments_raw; DROP TABLE IF EXISTS monthly_completion;
        DROP TABLE IF EXISTS customers; DROP TABLE IF EXISTS crm_contacts;
        CREATE TABLE customers (customer_id INTEGER PRIMARY KEY, customer_name TEXT, industry TEXT);
        CREATE TABLE enrollments_raw (
            enrollment_id TEXT PRIMARY KEY, customer_id INTEGER, start_month TEXT, course_category TEXT,
            course_hours REAL, status TEXT, learner_name TEXT, learner_email TEXT);
        CREATE TABLE crm_contacts (account TEXT, name TEXT, title TEXT, work_email TEXT);
    """)
    conn.executemany("INSERT INTO customers VALUES (?,?,?)", CUSTOMERS)
    n = 0
    for customer_id, _, _ in CUSTOMERS:
        for month in MONTHS:
            for _ in range(rng.randint(60, 90)):
                category = rng.choice(CATEGORIES)
                completion = 0.62
                # the story the demo question finds: a wave of compliance courses at Northwind in
                # the latest month, most of them never finished
                if customer_id == 1 and month == MONTHS[-1]:
                    category = rng.choice(["Compliance"] * 3 + CATEGORIES)
                    completion = 0.25 if category == "Compliance" else 0.62
                n += 1
                first, last = rng.choice(FIRST), rng.choice(LAST)
                email = f"{first.lower()}.{last.lower()}@mail.example" if rng.random() < 0.8 else None
                conn.execute("INSERT INTO enrollments_raw VALUES (?,?,?,?,?,?,?,?)",
                             (f"enr_{n:06d}", customer_id, month, category, round(rng.uniform(1, 12), 1),
                              "completed" if rng.random() < completion else "dropped", f"{first} {last}", email))
    conn.executescript("""
        CREATE VIEW enrollments_pii_free AS
            SELECT e.enrollment_id, c.customer_name, e.start_month, e.course_category, e.course_hours, e.status,
                   e.learner_email IS NOT NULL AS has_email
            FROM enrollments_raw e JOIN customers c USING (customer_id);
        CREATE TABLE monthly_completion AS
            SELECT customer_name, start_month, COUNT(*) AS enrollments,
                   SUM(status = 'completed') AS completed,
                   ROUND(1.0 * SUM(status = 'completed') / COUNT(*), 4) AS completion_rate,
                   ROUND(SUM(CASE WHEN status = 'completed' THEN course_hours ELSE 0 END), 1) AS learning_hours
            FROM enrollments_pii_free GROUP BY 1, 2;
    """)
    conn.executemany("INSERT INTO crm_contacts VALUES (?,?,?,?)", [
        ("Northwind", "Rina Segal", "Head of Learning", "rina.segal@northwind.example"),
        ("Northwind", "Tom Adler", "HR Manager", "tom.adler@northwind.example"),
        ("Bluebird", "Shira Gold", "COO", "shira.gold@bluebird.example")])
    conn.commit()
    conn.close()


def ensure() -> None:
    if not config.DB_PATH.exists():
        build()


if __name__ == "__main__":
    build()
    print("built", config.DB_PATH)
