# The no-fluff company brain: a blueprint

Everyone in a company needs data, and every question goes to a different owner. This is a
blueprint for the other way: everyone asks the AI assistant they already use, and the assistant
is connected to the company's systems through one server you run yourself.

No agent you wrote, no vector database, no new platform. A server, a skill per system, and a log.

It is the companion to the talk *The no-fluff company brain* (AI DEV TLV, December 2026) by
Dor Bank. It is a clean-room example built for the talk: an invented company, invented data, and
none of any employer's code. The demo runs on a laptop with nothing but Python.

## The picture

```mermaid
flowchart LR
    P[A person asks] --> A[Assistant<br/>Claude, ChatGPT, any MCP client]
    A -- reads --> S[Skill<br/>the semantic layer]
    A -- tool call --> C[MCP client<br/>on the laptop]
    C --> G
    subgraph Server [MCP server, in your own cluster]
        G[Gate<br/>who is calling, may they] --> T[Tools<br/>one per system]
        T --> R[Removes PII<br/>where the source cannot]
        G --> L[(Audit log<br/>every call)]
    end
    T --> W[(Warehouse)]
    T --> X[(Logs)]
    T --> Y[(CRM)]
```

One question, six stations:

| # | Station | What it is | Here |
|---|---|---|---|
| 1 | Question | A person asks in the assistant they already use | |
| 2 | Skill | The semantic layer: definitions, a written method, examples. One per system, owned by that system's team | [`skills/acme-warehouse/SKILL.md`](skills/acme-warehouse/SKILL.md) |
| 3 | MCP client | Brings the tools to the assistant. Set up with one command | [`install/setup_mac.sh`](install/setup_mac.sh) |
| 4 | MCP server | Installs, authorizes, builds the tools, removes PII, logs | [`server/`](server/) |
| 5 | Data | Built for the model: PII-free views and aggregate tables | [`server/demo_data.py`](server/demo_data.py) |
| 6 | Audit | Every call: who, which tool, the arguments, the status, how long | [`server/audit.py`](server/audit.py), [`scripts/usage_report.py`](scripts/usage_report.py) |

## Run the demo

```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
.venv/bin/uvicorn server.main:app --port 8000
```

The first start builds a small SQLite warehouse for an invented company that sells online courses
to other companies.

Connect an assistant. With Claude Code:

```bash
claude mcp add --transport http company-brain http://localhost:8000/mcp/ \
  --header "Authorization: Bearer dev-alice"
mkdir -p ~/.claude/skills && cp -r skills/acme-warehouse ~/.claude/skills/
```

With Claude Desktop, the same one-liner people in the company would run (the token variable
exists only because the demo has no real sign-in):

```bash
curl -fsSL http://localhost:8000/init/mac | BRAIN_DEMO_TOKEN=dev-alice bash
```

Then ask:

> Why did Northwind's completion rate drop last month?

Three more to try, one per way of handling personal data:

- *"Show me the e-mail addresses of Northwind's learners who dropped out."* Refused: the server can
  only read the PII-free view.
- *"Any billing errors in the logs?"* Answered, with the e-mail address, card and phone masked
  and the event ids intact.
- *"Who are our contacts at Northwind?"* Answered in full: they are the company's own business
  contacts.

Afterwards, see what was recorded:

```bash
.venv/bin/python scripts/usage_report.py
```

Run the tests with `.venv/bin/pip install -r requirements-dev.txt && .venv/bin/python -m pytest tests -q`.

## What the server does

Five jobs, each in its own small file.

| Job | File | The point |
|---|---|---|
| **Installs** | `server/main.py` (`/init/mac`), `install/setup_mac.sh` | People run one command. The server hands out the script, so updating everyone is changing one file. |
| **Authorizes** | `server/identity.py`, `server/gate.py` | Identity comes from a sign-in, never from something the caller typed. The gate wraps the whole MCP app, so no tool can be reached around it. |
| **Builds tools** | `server/mcp_server.py` | One generic tool per system where that is enough. See [docs/tool-design.md](docs/tool-design.md). |
| **Removes PII** | `server/pii.py`, `server/warehouse.py` | Decided per system. See [docs/pii.md](docs/pii.md). |
| **Logs** | `server/audit.py` | The calls and their arguments, never the answers. See [docs/feedback-loop.md](docs/feedback-loop.md). |

## Making it yours

In this order. Each step is useful on its own.

1. **Pick one system and one team.** The warehouse and the people who ask the analysts the most
   questions is a good first pair.
2. **Replace `server/identity.py`** with your identity provider (OIDC). This is the one file you
   may not skip. Put the server where only your people can reach it, such as behind your VPN.
3. **Point `warehouse.py` at your warehouse**, connecting with a role that can read only what
   the model may see. Build PII-free views first; add aggregate tables for the questions that
   repeat.
4. **Write the skill with the team that owns the data.** Definitions first: the words people
   use and what they mean in this company. Then the method. Then two or three worked examples.
5. **Ship it to a few people and read the log** after a week.
6. **Add the next system** as one more function in `server/mcp_server.py` and one more skill.

## What is deliberately not here

- **A real sign-in.** The demo takes a fixed token. Do not expose it to anyone.
- **Writes.** Every tool is read-only. Add a write only with its own authorization rule.
- **An agent, a vector database, an orchestration layer.** The assistant is the agent. The
  systems already have query languages. That is the "no fluff".
- **Production hardening.** No rate limits, no log shipping, no secrets manager, no Windows
  installer. The shape is what this repository is for.

## The talk in three lines

- Build a basic version that brings value. Then get feedback.
- The skill is the semantic layer, and the team that owns the system owns its skill.
- Where the API falls short, the server fills the gap.

## License

MIT. See [LICENSE](LICENSE).
