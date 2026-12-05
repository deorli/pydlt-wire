---
tags: [pydlt-wire, adr]
status: proposed
date: 2026-12-05
---

# ADR-001: Which DLT protocol version first?

Back to [[pyDLT-wire Home]] · Related: [[DLT Wire Format Cheatsheet]], [[Architecture Overview]]

## Context
- The project says it aligns with **AUTOSAR PRS R24-11**. That PRS specifies protocol **version 2** (4-byte `HTYP2`, `TMSP2`, `MSID`, …). Version 1 remains valid but is specified in the **R20-11** PRS.
- The **README** describes v1 fields; `types.py` models v2 → conflict (see [[Project Status 2026-12-05]]).
- Practical world: COVESA dlt-daemon added v2 support only in its 3.0.0 line, and most ECUs/tools you'll meet on a UART today still speak **v1**. DLT Viewer `.dlt` files with the `DLT\x01` storage header are v1.

## Options

| | A: v1 first | B: v2 first | C: both from the start |
|---|---|---|---|
| Matches "R24-11" claim | partly (still valid, older spec) | ✅ | ✅ |
| Testable with real devices / DLT Viewer now | ✅ | ⚠️ limited | ✅ |
| Amount of reference material & examples | ✅ lots | ⚠️ little | — |
| Complexity for MVP | low | medium (more optional fields, segmentation) | high |
| Risk | must design for v2 later | hard to verify output | slow start, may stall |

## Recommendation (mine, for your decision): **A, but designed for B**
1. Implement **v1 end-to-end** for the MVP (M2–M5). You can verify every step with real tools, and that feedback loop matters most while learning.
2. Keep the architecture version-aware: the framer/parser **reads the version field and dispatches** (`parse_v1` / `parse_v2`). Unknown version → counted & skipped, not a crash.
3. Add v2 in M8. Keep your current `types.py` v2 work: move it to a `v2` module, don't delete it.
4. Update README wording: "Implements DLT protocol v1 (PRS R20-11); v2 (PRS R24-11) planned."

> [!question] Open
> - Do you have a target device? What does it emit, v1 or v2? That fact should override everything above.
> - Where exactly the version bits sit in `HTYP2` needs checking in the R24-11 PDF before writing the dispatcher.

## Decision
_Pending: fill in after deciding._
