import json

from fastapi.testclient import TestClient

from server import config
from server.main import create_app

HEADERS = {"accept": "application/json, text/event-stream", "content-type": "application/json"}


def call(client, tool, args, token="dev-alice"):
    headers = dict(HEADERS, **({"authorization": f"Bearer {token}"} if token else {}))
    body = {"jsonrpc": "2.0", "id": 1, "method": "tools/call", "params": {"name": tool, "arguments": args}}
    return client.post("/mcp/", json=body, headers=headers)


def events():
    return [json.loads(line) for line in config.AUDIT_PATH.read_text().splitlines()] if config.AUDIT_PATH.exists() else []


def client():
    return TestClient(create_app(), base_url="http://localhost:8000")


def test_no_credential_is_a_401_and_nothing_runs():
    with client() as c:
        assert call(c, "warehouse_query", {"sql": "SELECT 1 FROM customers"}, token=None).status_code == 401
        assert c.post("/mcp/", json={"jsonrpc": "2.0", "id": 1, "method": "tools/list"}, headers=HEADERS).status_code == 401
    assert events() == []


def test_a_signed_in_call_runs_and_is_logged_without_its_answer():
    with client() as c:
        r = call(c, "warehouse_query", {"sql": "SELECT customer_name FROM customers ORDER BY 1"})
    assert r.status_code == 200 and "Northwind" in r.text
    (e,) = events()
    assert (e["caller"], e["tool"], e["status"]) == ("alice@acme.example", "warehouse_query", "ok")
    assert e["args"] == {"sql": "SELECT customer_name FROM customers ORDER BY 1"}
    assert "Northwind" not in json.dumps(e)


def test_a_refused_query_is_logged_as_a_failure():
    with client() as c:
        r = call(c, "warehouse_query", {"sql": "SELECT * FROM enrollments_raw"})
    assert "not available" in r.text
    assert events()[0]["status"] == "tool_error"


def test_someone_outside_the_company_is_refused_and_logged():
    with client() as c:
        r = call(c, "crm_contacts", {"account": "Northwind"}, token="dev-mallory")
    assert r.status_code == 200 and "forbidden" in r.json()["error"]["message"] and "rina" not in r.text.lower()
    assert events()[0]["status"] == "rejected"


def test_the_tools_are_listed_for_a_signed_in_client():
    with client() as c:
        r = c.post("/mcp/", json={"jsonrpc": "2.0", "id": 1, "method": "tools/list"},
                   headers=dict(HEADERS, authorization="Bearer dev-alice"))
    assert {t["name"] for t in r.json()["result"]["tools"]} == {"warehouse_query", "logs_search", "crm_contacts"}


def test_the_install_script_is_served_with_the_server_address():
    with client() as c:
        script = c.get("/init/mac").text
    assert "__SERVER_URL__" not in script
    assert f'SERVER="{config.PUBLIC_URL}"' in script
