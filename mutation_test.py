"""变异测试：拆掉引擎或闸门的一部分，看自检能不能发现。只改内存里的函数，不改文件。"""
import json, copy
import certmem
from certmem import Memory
import draft_gate

cases = json.load(open("cases/cases.json"))

def build(c, cls=Memory):
    m = cls()
    for s, a, v, t, r in c["facts"]: m.add(s, a, v, t, r)
    for s, a, t, r in c.get("deletes", []): m.delete(s, a, t, r)
    for s, a, ss, sa, cond, rep in c.get("rules", []): m.add_rule(s, a, ss, sa, cond, rep)
    return m

def check_engine():
    bad = []
    for c in cases:
        r = build(c).query(*c["query"])
        if r["status"] != c["expected"]["status"] or ("value" in c["expected"] and r.get("value") != c["expected"]["value"]):
            bad.append(c["id"])
    return bad

results = {}
results["baseline"] = check_engine()

# 变异 1：优先级把没日期当成最新（valid_time None -> 无穷大）
orig = certmem.outranks
def m1(f, g):
    ft = f.valid_time if f.valid_time is not None else 10**9
    gt = g.valid_time if g.valid_time is not None else 10**9
    return f.trust > g.trust or (f.trust == g.trust and ft > gt)
certmem.outranks = m1
results["mut1_undated_as_newest"] = check_engine()
certmem.outranks = orig

# 变异 2：忽略 trust，只按 valid time
def m2(f, g):
    return f.valid_time is not None and g.valid_time is not None and f.valid_time > g.valid_time
certmem.outranks = m2
results["mut2_ignore_trust"] = check_engine()
certmem.outranks = orig

# 变异 3：不处理依赖规则
class NoRules(Memory):
    def add_rule(self, *a, **k): pass
def check_norules():
    bad = []
    for c in cases:
        r = build(c, NoRules).query(*c["query"])
        if r["status"] != c["expected"]["status"] or ("value" in c["expected"] and r.get("value") != c["expected"]["value"]):
            bad.append(c["id"])
    return bad
results["mut3_no_dependency_rules"] = check_norules()

# 变异 4：不处理删除
class NoDelete(Memory):
    def delete(self, *a, **k): pass
def check_nodel():
    bad = []
    for c in cases:
        r = build(c, NoDelete).query(*c["query"])
        if r["status"] != c["expected"]["status"] or ("value" in c["expected"] and r.get("value") != c["expected"]["value"]):
            bad.append(c["id"])
    return bad
results["mut4_no_deletion"] = check_nodel()

# 变异 5：草稿闸门在记忆不确定时也放行
drafts = json.load(open("out/draft-results.json"))
def check_gate(fn):
    bad = []
    for d in drafts:
        label, _ = fn(None, d["memory"], d["draft"])
        if label != d["expected"]: bad.append(d["id"])
    return bad
# 重新按草稿键跑：保存查询 attr
attrs = {"D01":"refund_amount","D02":"refund_amount","D03":"refund_amount","D04":"refund_amount","D05":"delivery_status","D06":"delivery_status","D07":"refund_status","D08":"refund_status"}
def run_gate(g):
    bad = []
    for d in drafts:
        label, _ = g(attrs[d["id"][:3]], d["memory"], d["draft"])
        if label != d["expected"]: bad.append(d["id"])
    return bad
results["gate_baseline"] = run_gate(draft_gate.gate)
orig_gate = draft_gate.gate
def lax_gate(attr, mem_result, draft):
    if mem_result["status"] != "determined":
        return "待人工审核的草稿", "放行"
    return orig_gate(attr, mem_result, draft)
results["mut5_gate_allows_undetermined"] = run_gate(lax_gate)

for k, v in results.items():
    print(f"{k:34} caught={len(v)} {v}")
json.dump(results, open("out/mutation-results.json", "w"), ensure_ascii=False, indent=1)
ok = results["baseline"] == [] and results["gate_baseline"] == [] and all(results[k] for k in results if k.startswith("mut"))
print("mutation test", "PASS" if ok else "FAIL")
raise SystemExit(0 if ok else 1)
