"""Every tool call, one JSON line each: who, which tool, the arguments, the status, how long.

The arguments are kept (the SQL is the most useful thing in the log). The answers are not: the log
would become a second copy of your data, with none of the source system's access rules.
"""
import json
import threading
import time

from . import config

_lock = threading.Lock()


def record(caller: str, tool: str, args: dict, status: str, ms: int, reason: str | None = None) -> None:
    event = {"ts": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "caller": caller, "tool": tool,
             "args": args, "status": status, "ms": ms}
    if reason:
        event["reason"] = reason
    with _lock, open(config.AUDIT_PATH, "a", encoding="utf-8") as f:
        f.write(json.dumps(event, ensure_ascii=False) + "\n")
