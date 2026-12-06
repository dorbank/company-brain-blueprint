"""A stand-in for a log platform. The lines hold personal data, as production logs do."""
from .pii import safe_redact

_LINES = [
    {"ts": "2026-11-18T09:12:44Z", "service": "billing-sync", "level": "error", "event_id": "7300418822915531",
     "message": "renewal failed for dana@shop.example, card 4111 1111 1111 1111: declined by the bank"},
    {"ts": "2026-11-18T09:13:02Z", "service": "billing-sync", "level": "info", "event_id": "7300418822915532",
     "learner_name": "Dana Levi", "message": "retry scheduled, reminder sent to +1 (415) 555-0134"},
    {"ts": "2026-11-18T10:40:10Z", "service": "video-player", "level": "error", "event_id": "7300418822915533",
     "message": "lesson stream timed out after 30s for customer_id=1"},
    {"ts": "2026-11-19T07:05:51Z", "service": "certificate-mailer", "level": "warn", "event_id": "7300418822915534",
     "message": "certificate e-mail bounced, asked omer@northwind.example to confirm the address"},
]


def search(query: str, level: str = "") -> dict:
    """Lines whose message or service contains `query`. One return, through the redactor."""
    q = query.lower()
    hits = [line for line in _LINES
            if (q in line["message"].lower() or q in line["service"]) and (not level or line["level"] == level)]
    return safe_redact({"lines": hits, "count": len(hits)})
