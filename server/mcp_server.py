"""The tools. One server for the whole company; one generic tool per system where that is enough.

The docstrings are the tools' real documentation: every client reads them when it lists the tools,
whether or not the matching skill is loaded. Say what the tool is for, what it will refuse, and
where to look first.

Every tool that talks to another system is async and does its work on a worker thread, so one slow
system cannot block the event loop (and the health check) for everyone else.
"""
import asyncio

from mcp.server.fastmcp import FastMCP

from . import crm, logs, warehouse



async def warehouse_query(sql: str) -> dict:
    """Run one read-only SQL query (SQLite dialect) on Acme's data warehouse.

    Load the acme-warehouse skill first: it holds the metric definitions and the method.
    Tables: monthly_completion (one row per customer and month: start here), enrollments_pii_free
    (one row per enrollment), customers. Personal data is not available through this tool.
    Only a single SELECT over those tables runs; anything else is refused with the reason.
    """
    return await asyncio.to_thread(warehouse.run_query, sql)


async def logs_search(query: str, level: str = "") -> dict:
    """Search production logs for a word or a service name. `level`: error, warn or info.

    Personal data in the lines (e-mail addresses, phone and card numbers, names) is masked before
    the answer leaves the server. Ids are never masked, so an event can still be followed.
    """
    return await asyncio.to_thread(logs.search, query, level)


async def crm_contacts(account: str) -> dict:
    """Business contacts at a customer account, from the CRM. `account` matches part of the name."""
    return await asyncio.to_thread(crm.contacts, account)


TOOLS = [warehouse_query, logs_search, crm_contacts]


def build() -> FastMCP:
    """A new server with every tool registered. Adding a system is adding a function to TOOLS."""
    mcp = FastMCP("company-brain", stateless_http=True, json_response=True, streamable_http_path="/")
    for tool in TOOLS:
        mcp.tool()(tool)
    return mcp
