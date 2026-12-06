# Personal data: decide it per system

There is no single rule. For each system you connect, ask one question: **how far should the
personal data in it travel?** There are three answers, and the demo has one of each.

| Answer | When | In the demo |
|---|---|---|
| **It never leaves the source.** The server's own database role can read only tables and views with no personal data in them. | The source can enforce it (a warehouse with roles and views). | `warehouse_query`: the raw table exists, the server is only allowed the PII-free view. |
| **It reaches the server and is removed there.** Every response is masked before it goes out, and masking fails closed. | The source cannot hold it back (logs, free text). | `logs_search`, through `server/pii.py`. |
| **It passes.** | The data is the company's own to use: its business contacts, where the company is the controller, not a processor acting for someone else. | `crm_contacts`. |

Prefer the first. It is the only one where a bug in your server cannot leak anything, because the
server never held the data.

## If you mask in the server

- **One exit.** The client module returns through the masking function, in one place. A second
  `return` added later is how unmasked data gets out.
- **Fail closed.** If masking raises, return an error, not the response.
- **Never mask ids.** An event id, an order id, a trace id: these are how the next
  question gets asked. Masking them makes the tool useless and teaches people to go around it.
- **Know what it misses.** Pattern-based masking does not see a name or an address written in
  free text. Say so in the tool's description, and test against real payloads, not invented ones.

## If you build PII-free views

- Replace a personal column with a flag where the flag is what analysis needs (`has_email`).
- Put the lock in the database: a role for the server that has been granted only those objects.
  The SQL guard in `server/warehouse.py` is there to explain a refusal, not to be the wall.

## Who decides

Whoever owns privacy at your company, per system, before it is connected. The third row above is
a legal position, not a technical one.
