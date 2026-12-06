"""The gate every MCP request passes: who is calling, may they, and a log line for each tool call.

It wraps the MCP app as plain ASGI middleware, so no tool can be reached around it and no tool has
to remember to check anything.

  no valid credential      -> 401 (for a real sign-in, this is what starts the browser flow)
  signed in, not allowed   -> the tool call fails with a JSON-RPC error; still logged
  allowed                  -> the call runs; the log gets caller, tool, arguments, status, duration
"""
import json
import time

from . import audit, identity


async def _read_body(receive) -> bytes:
    body = b""
    while True:
        message = await receive()
        body += message.get("body", b"")
        if not message.get("more_body"):
            return body


async def _respond(send, status: int, payload: dict) -> None:
    data = json.dumps(payload).encode()
    await send({"type": "http.response.start", "status": status,
                "headers": [(b"content-type", b"application/json"), (b"content-length", str(len(data)).encode())]})
    await send({"type": "http.response.body", "body": data})


class Gate:
    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http":
            return await self.app(scope, receive, send)

        headers = {k.decode().lower(): v.decode() for k, v in scope["headers"]}
        body = await _read_body(receive)
        try:
            message = json.loads(body) if body else {}
        except ValueError:
            message = {}
        call = message if isinstance(message, dict) and message.get("method") == "tools/call" else None
        params = (call or {}).get("params") or {}
        tool, args = params.get("name", ""), params.get("arguments") or {}

        caller = identity.verify(headers)
        if caller is None:
            return await _respond(send, 401, {"error": "sign in first"})
        if not identity.allowed(caller):
            if call:
                audit.record(caller, tool, args, "rejected", 0, reason="not allowed")
                return await _respond(send, 200, {"jsonrpc": "2.0", "id": call.get("id"),
                                                  "error": {"code": -32001, "message": "forbidden: this account may not use these tools"}})
            return await _respond(send, 403, {"error": "forbidden"})

        sent = False

        async def replay():
            nonlocal sent
            if sent:
                return await receive()
            sent = True
            return {"type": "http.request", "body": body, "more_body": False}

        if not call:                      # handshake, tools/list: pass through, nothing to log
            return await self.app(scope, replay, send)

        started, status, chunks = time.monotonic(), 0, []

        async def watch(event):
            nonlocal status
            if event["type"] == "http.response.start":
                status = event["status"]
            elif event["type"] == "http.response.body":
                chunks.append(event.get("body", b""))
            await send(event)

        try:
            await self.app(scope, replay, watch)
        finally:
            outcome = "ok" if status == 200 else f"http_{status}"
            try:                          # the answer itself is not kept, only whether it failed
                result = json.loads(b"".join(chunks)).get("result") or {}
                first = (result.get("content") or [{}])[0].get("text", "")
                if result.get("isError") or (first.lstrip().startswith("{") and "error" in json.loads(first)):
                    outcome = "tool_error"
            except (ValueError, AttributeError):
                pass
            audit.record(caller, tool, args, outcome, int((time.monotonic() - started) * 1000))
