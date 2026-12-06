# Tools are designed, not generated from the API

Every tool you register is loaded into every person's assistant, on every conversation. Twenty
systems with ten tools each is two hundred descriptions the model reads before the first word.

## Aim for one generic tool per system

Where the system already has a query language (SQL, a search syntax, a REST path), expose that:
one tool, one argument. The model writes the query; the skill teaches it the system. This is
`warehouse_query` in the demo.

Add a second or third tool only when one cannot carry the case.

## Three kinds of tool

1. **Simple.** One call to one system. `warehouse_query(sql)`.
2. **Consolidated.** The system's API cannot answer the question in one request, so the server
   does the work. Typical case: "search what was said on this customer's calls" against an API
   that can only list calls by date and fetch one transcript at a time. The server keeps an index,
   fetches the transcripts, searches them, and returns only the matching lines. Many API calls
   become one tool call.
3. **Cross-system.** One tool that touches two systems, because a rule spans them. Typical case:
   before writing to the sales-engagement tool, check in the CRM that the caller owns the account.

## The description is the documentation

Clients list the tools whether or not a skill is loaded, so the docstring is the one piece of
guidance that always arrives. In it: what the tool is for, what it refuses, which skill to load,
and what to do first. If people keep using a tool wrongly, fix the docstring before the skill.

## Refuse with the fix

A refusal that says only "not allowed" gets retried unchanged. Say what is wrong and what would
work: name the allowed tables, the limit that was exceeded, the narrower call to make.

## Never return half an answer

A result cut at a row limit looks like a complete one. Refuse it and say how to narrow the query.

## Read-only first

Start with reads. Add a write only with its own authorization rule (who may change what), checked
in the server against a system of record, never against something the caller typed.
