#!/usr/bin/env python3
"""Answer-key bias check for the labs' exam-style questions (fails the build on bias).

Rules: no answer letter on more than 35% of items, the correct option the strictly longest in no more than
a third of items, every lab has four options A-D, an answer among them, and a reason for each wrong option.
CCDVF_DOMAINS=2 python3 build/check_mcq.py checks one domain while you write it (the totals rules then warn only).
"""
import os
import sys
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import course as CO  # noqa: E402

labs = CO.labs()
bad = []
for l in labs:
    o = l.get("options", {})
    if sorted(o) != ["A", "B", "C", "D"]: bad.append(f"Lab {l['id']}: options must be A-D")
    if l.get("answer") not in o: bad.append(f"Lab {l['id']}: answer {l.get('answer')} not an option")
    if sorted(l.get("wrong", {})) != sorted(k for k in o if k != l.get("answer")): bad.append(f"Lab {l['id']}: 'wrong' must explain each wrong option")
    for f in ("question", "why", "trap", "fix", "see", "goal", "files", "cmds", "title"):
        if not l.get(f): bad.append(f"Lab {l['id']}: missing {f}")
letters = Counter(l["answer"] for l in labs)
longest = [l["id"] for l in labs if len(l["options"][l["answer"]]) > max(len(v) for k, v in l["options"].items() if k != l["answer"])]
n = len(labs)
print(f"{n} items · answers {dict(sorted(letters.items()))} · correct option strictly longest in {len(longest)} ({', '.join(longest) or 'none'})")
partial = bool(os.environ.get("CCDVF_DOMAINS"))
total_bad = []
if n and max(letters.values()) / n > 0.35: total_bad.append(f"letter {letters.most_common(1)[0][0]} on {max(letters.values())}/{n} items (> 35%)")
if n and len(longest) / n > 1 / 3: total_bad.append(f"correct option longest in {len(longest)}/{n} items (> 1/3)")
for b in bad: print("FAIL", b)
for b in total_bad: print(("WARN " if partial else "FAIL ") + b)
sys.exit(1 if bad or (total_bad and not partial) else 0)
