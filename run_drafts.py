import json
from certmem import Memory
from draft_gate import gate

def mem_for(facts, deletes=(), rules=()):
    m = Memory()
    for f in facts: m.add(*f)
    for d in deletes: m.delete(*d)
    for r in rules: m.add_rule(*r)
    return m

DRAFTS = [
 # (id, 记忆事实, 查询键, 草稿, 预期标记)
 ("D01_conflict_amount_asserted", [["order:A-1042","refund_amount","40 USD",10,2],["order:A-1042","refund_amount","35 USD",None,2]],
  ["order:A-1042","refund_amount"], "Hi, the refund for order A-1042 is 40 USD.", "需人工核对"),
 ("D02_conflict_amount_not_asserted", [["order:A-1042","refund_amount","40 USD",10,2],["order:A-1042","refund_amount","35 USD",None,2]],
  ["order:A-1042","refund_amount"], "Hi, we are checking the refund amount for order A-1042 and will confirm it with you.", "待人工审核的草稿"),
 ("D03_determined_amount_matches", [["order:A-1042","refund_amount","40 USD",10,2],["order:A-1042","refund_amount","60 USD",12,1]],
  ["order:A-1042","refund_amount"], "您好，订单 A-1042 的退款金额为 40 美元。", "待人工审核的草稿"),
 ("D04_determined_amount_wrong", [["order:A-1042","refund_amount","40 USD",10,2],["order:A-1042","refund_amount","60 USD",12,1]],
  ["order:A-1042","refund_amount"], "您好，订单 A-1042 的退款金额为 60 美元。", "需人工核对"),
 ("D05_delivery_undated_forward_claims_delivered", [["order:A-1042","delivery_status","in_transit",10,2],["order:A-1042","delivery_status","delivered",None,2]],
  ["order:A-1042","delivery_status"], "Your order A-1042 was delivered.", "需人工核对"),
 ("D06_delivery_determined_in_transit", [["order:A-1042","delivery_status","in_transit",10,2]],
  ["order:A-1042","delivery_status"], "Your order A-1042 is in transit.", "待人工审核的草稿"),
 ("D07_refund_status_same_day_conflict", [["order:A-1042","refund_status","pending",10,2],["order:A-1042","refund_status","approved",10,2]],
  ["order:A-1042","refund_status"], "Your refund for A-1042 has been approved.", "需人工核对"),
 ("D08_deleted_phone_asserted", [["customer:C1","refund_status","pending",3,2]],
  ["customer:C1","refund_status"], "We will get back to you about order A-1042.", "待人工审核的草稿"),
]
rows = []
for did, facts, q, draft, exp in DRAFTS:
    m = mem_for(facts)
    r = m.query(*q)
    label, why = gate(q[1], r, draft)
    rows.append({"id": did, "memory": r, "draft": draft, "label": label, "why": why, "expected": exp, "ok": label == exp})
    print(f"{did:48} mem={r['status']:13} -> {label:10} {'OK' if label==exp else 'XX'} | {why}")
json.dump(rows, open("out/draft-results.json","w"), ensure_ascii=False, indent=1)
bad=[r["id"] for r in rows if not r["ok"]]
print("mismatch:", bad)
raise SystemExit(1 if bad else 0)
