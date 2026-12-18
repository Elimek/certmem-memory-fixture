import json, sys
from certmem import Memory, newest_by_arrival, newest_by_valid_time, highest_trust_then_valid

cases = json.load(open("cases/cases.json"))
rows = []
for c in cases:
    m = Memory()
    for s, a, v, t, r in c["facts"]:
        m.add(s, a, v, t, r)
    for s, a, t, r in c.get("deletes", []):
        m.delete(s, a, t, r)
    for s, a, ss, sa, cond, rep in c.get("rules", []):
        m.add_rule(s, a, ss, sa, cond, rep)
    q = tuple(c["query"])
    res = m.query(*q)
    ok = res["status"] == c["expected"]["status"] and ("value" not in c["expected"] or res.get("value") == c["expected"]["value"])
    base = {k: f(m, *q) for k, f in [("newest_by_arrival", newest_by_arrival), ("newest_by_valid_time", newest_by_valid_time), ("highest_trust_then_valid", highest_trust_then_valid)]}
    rows.append({"id": c["id"], "desc": c["desc"], "expected": c["expected"], "certmem": res, "ok": ok, "baselines": base})
json.dump(rows, open("out/results.json", "w"), ensure_ascii=False, indent=1)
print(f"{'case':40} {'expected':28} {'certmem':40} ok | arrival | valid_time | trust")
for r in rows:
    e = r["expected"]["status"] + (":" + r["expected"]["value"] if "value" in r["expected"] else "")
    cm = r["certmem"]["status"] + (":" + r["certmem"]["value"] if "value" in r["certmem"] else "")
    b = r["baselines"]
    print(f"{r['id']:40} {e:28} {cm:40} {'OK' if r['ok'] else 'XX'} | {b['newest_by_arrival']} | {b['newest_by_valid_time']} | {b['highest_trust_then_valid']}")
bad = [r["id"] for r in rows if not r["ok"]]
print("mismatch:", bad)
sys.exit(1 if bad else 0)
