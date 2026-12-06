from server import logs, pii


def test_email_keeps_only_its_domain():
    assert pii.redact("ask dana@shop.example today") == "ask ****@shop.example today"


def test_a_card_number_is_masked_and_an_id_is_not():
    assert pii.redact("card 4111 1111 1111 1111") == "card ****1111"
    assert pii.redact("event 7300418822915531") == "event 7300418822915531"


def test_a_value_under_an_id_key_is_never_touched():
    assert pii.redact({"event_id": "4111111111111111"}) == {"event_id": "4111111111111111"}


def test_a_phone_number_is_masked():
    assert "555" not in pii.redact("call +1 (415) 555-0134")


def test_name_keys_are_masked_wherever_they_sit():
    assert pii.redact({"a": [{"customer_name": "Dana Levi", "id": "cb_000001"}]}) == {"a": [{"customer_name": "[NAME]", "id": "cb_000001"}]}


def test_masking_fails_closed(monkeypatch):
    monkeypatch.setattr(pii, "redact", lambda value: 1 / 0)
    assert "withheld" in pii.safe_redact({"x": "dana@shop.example"})["error"]


def test_log_lines_leave_masked_with_their_ids():
    out = logs.search("billing")
    text = str(out)
    assert out["count"] == 2 and "7300418822915531" in text
    assert "dana@" not in text and "4111" not in text.replace("****1111", "") and "Dana Levi" not in text
