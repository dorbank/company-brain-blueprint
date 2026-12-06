from server import config, warehouse


def test_an_allowed_select_runs():
    out = warehouse.run_query("SELECT customer_name, completion_rate FROM monthly_completion WHERE start_month = '2026-11'")
    assert out["row_count"] == 5 and out["columns"] == ["customer_name", "completion_rate"]


def test_the_raw_table_is_refused_and_the_refusal_names_what_is_available():
    out = warehouse.run_query("SELECT learner_email FROM enrollments_raw")
    assert "enrollments_raw" in out["error"] and "enrollments_pii_free" in out["error"]


def test_the_raw_table_is_refused_inside_a_cte_and_a_subquery():
    for sql in ("WITH x AS (SELECT * FROM enrollments_raw) SELECT * FROM x",
                "SELECT * FROM customers WHERE customer_id IN (SELECT customer_id FROM enrollments_raw)"):
        assert "error" in warehouse.run_query(sql)


def test_only_one_select():
    assert "error" in warehouse.run_query("DELETE FROM customers")
    assert "error" in warehouse.run_query("SELECT 1 FROM customers; SELECT 2 FROM customers")


def test_the_view_has_no_personal_columns():
    out = warehouse.run_query("SELECT * FROM enrollments_pii_free LIMIT 1")
    assert "has_email" in out["columns"]
    assert not {"learner_email", "learner_name"} & set(out["columns"])


def test_a_result_over_the_cap_is_refused_whole(monkeypatch):
    monkeypatch.setattr(config, "MAX_ROWS", 10)
    out = warehouse.run_query("SELECT * FROM enrollments_pii_free")
    assert "rows" not in out and "nothing was returned" in out["error"]


def test_the_demo_question_has_an_answer():
    """Northwind's completion rate drops in the latest month, and compliance courses are why."""
    rate = dict(warehouse.run_query(
        "SELECT start_month, completion_rate FROM monthly_completion WHERE customer_name = 'Northwind'")["rows"])
    assert rate["2026-11"] < rate["2026-10"] - 0.1
    by_category = {r[0]: r[1] for r in warehouse.run_query(
        "SELECT course_category, AVG(status = 'completed') FROM enrollments_pii_free "
        "WHERE customer_name = 'Northwind' AND start_month = '2026-11' GROUP BY 1")["rows"]}
    assert by_category["Compliance"] == min(by_category.values())
