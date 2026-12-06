"""What the audit log says, in one screen. The start of the feedback loop.

    python scripts/usage_report.py [audit.jsonl]

Three things to look for:
  the same tool called many times in a row by one person   maybe one answer costs too many calls
  failed calls                                             usually the skill and the data disagree
  slow calls                                               a candidate for an aggregate table or a cache
"""
import json
import statistics
import sys
from collections import Counter, defaultdict

path = sys.argv[1] if len(sys.argv) > 1 else "audit.jsonl"
events = [json.loads(line) for line in open(path, encoding="utf-8") if line.strip()]
if not events:
    sys.exit("no calls logged yet")

by_tool, by_caller, failed, latency = Counter(), Counter(), Counter(), defaultdict(list)
for e in events:
    by_tool[e["tool"]] += 1
    by_caller[e["caller"]] += 1
    latency[e["tool"]].append(e["ms"])
    if e["status"] != "ok":
        failed[e["tool"]] += 1

print(f"{len(events)} calls, {len(by_caller)} people\n")
print(f"{'tool':<22}{'calls':>7}{'failed':>8}{'p50 ms':>9}{'max ms':>9}")
for tool, n in by_tool.most_common():
    ms = latency[tool]
    print(f"{tool:<22}{n:>7}{failed[tool]:>8}{int(statistics.median(ms)):>9}{max(ms):>9}")
print("\nby person")
for caller, n in by_caller.most_common():
    print(f"  {caller:<32}{n:>6}")
