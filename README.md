# certmem-memory-fixture

A small memory-conflict fixture shaped after arXiv 2612.24625, "CertMem: Towards Reliable Long-Term Memory for LLM Agents via Certain Answers". Standard library only. It is a simplified reimplementation from the paper text, not the authors' code and not a reproduction.

When records for the same fact conflict and cannot be ordered by source trust and valid time, the query returns `undetermined` instead of picking the newest or last-written value. `draft_gate.py` applies this to synthetic customer-support drafts: if the memory is undetermined and the draft asserts a refund amount, delivery status, or refund status, the draft is marked 需人工核对 (needs human check).

All data is synthetic: order A-1042, refund 40 USD.

## Run

```bash
bash self_check.sh
```

Exit code 0 means the 16 memory cases, 8 draft cases, the shuffle property check, and the mutation test all passed. `NOTES.md` is the study note (Chinese).

The same check is wired into the synthetic draft flow in `synthetic-cs-draft-memory-checks`.

## License

MIT. Copyright (c) 2026 Elimek. See `LICENSE`.
