# From feedback to fix

Ship a basic version that is already useful, then listen. There are two sources.

## The log

`python scripts/usage_report.py` is the smallest version. Look for:

- **The same tool, again and again, by one person in one task.** Not proof the tool is loved. It
  often means one answer costs too many calls.
- **Failed calls.** Usually the skill describes the data one way and the data is another.
- **Slow calls.** A candidate for an aggregate table or a cache.
- **Who is absent.** Count the share of each team that used it, not the number of calls. A team
  of twelve where eleven use it is doing better than a busier team where half do.

## People

Mostly complaints, and they are the useful kind: "why is this system not in there?", "this takes
forever". Give them one obvious place to land.

## What you change

There is no one-to-one mapping from signal to fix. For each problem, pick from four:

1. **Sharpen the skill.** A definition, a step in the method, an example.
2. **Expose more data.** Another table, or another system.
3. **Tune the tools.** One call where it used to take many.
4. **Cache on the server.** For what repeats, or runs slow.

## Who changes it

The team that owns the system owns its skill: analysts for the warehouse, revenue operations for
the CRM, the platform team for the logs. One person cannot keep fifteen systems' definitions
right, and the owners already know when theirs changed.
