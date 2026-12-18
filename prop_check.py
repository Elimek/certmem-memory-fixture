"""性质检查：同一组事实换写入顺序，答案不变；undetermined 的返回里不带候选值。"""
import json, itertools, random
from certmem import Memory
cases = json.load(open("cases/cases.json"))
fails = []
n = 0
for c in cases:
    base = None
    facts = c["facts"]
    perms = list(itertools.permutations(range(len(facts))))
    if len(perms) > 24:
        random.seed(0); perms = random.sample(perms, 24)
    for p in perms:
        m = Memory()
        for i in p:
            m.add(*facts[i])
        for s, a, t, r in c.get("deletes", []): m.delete(s, a, t, r)
        for s, a, ss, sa, cond, rep in c.get("rules", []): m.add_rule(s, a, ss, sa, cond, rep)
        r = m.query(*c["query"])
        key = (r["status"], r.get("value"))
        n += 1
        if base is None: base = key
        elif key != base: fails.append((c["id"], p, key, base))
        if r["status"] == "undetermined" and ("value" in r or "candidates" in r):
            fails.append((c["id"], "undetermined leaks candidates"))
print(f"permutations checked: {n}; failures: {len(fails)}")
for f in fails[:10]: print(f)
raise SystemExit(1 if fails else 0)
