---
tags: [pydlt-wire, moc]
updated: 2026-12-05
---

# pyDLT-wire — Home

> [!abstract] One-liner
> A spec-driven, wire-level AUTOSAR DLT receiver for Python: **bytes in from UART/USB-CDC → framed & parsed DLT messages → `.dlt` files** that open in standard viewers.

## Where are we? (2026-12-05)

> [!info] Short version
> **Milestone M0 (Foundation)** is ~90 % done. **M1 (Spec & data model)** is started.
> No wire-level logic exists yet: nothing frames, parses or writes DLT bytes today.
> Last code change: **2026-03-27**. Then a ~8-month pause.

- Full status and review findings → [[Project Status 2026-12-05]]
- What's next → [[Roadmap]]

## Map of notes

| Area | Note | What's inside |
|---|---|---|
| Architecture | [[Architecture Overview]] | Layers, data flow, target package layout, design rules |
| Roadmap | [[Roadmap]] | Milestones M0–M8 with done / to-do checklists |
| Status | [[Project Status 2026-12-05]] | What exists, what works, issues found in code & tests |
| Decisions | [[ADR-001 Protocol version]] | DLT v1 vs v2 (**needs your decision**) |
| Decisions | [[ADR-002 Message data model]] | TypedDict vs dataclasses for parsed messages |
| Reference | [[DLT Wire Format Cheatsheet]] | Byte layouts you need while coding |

## Next 3 steps

1. Decide [[ADR-001 Protocol version]] (everything else depends on it).
2. Commit the uncommitted work and fix the quick wins from [[Project Status 2026-12-05#Quick wins]].
3. Start **M2: header parser**. It's pure functions, so you can test it without any hardware.
