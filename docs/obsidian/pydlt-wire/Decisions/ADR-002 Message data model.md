---
tags: [pydlt-wire, adr]
status: proposed
date: 2026-12-05
---

# ADR-002: How to represent parsed messages

Back to [[pyDLT-wire Home]] · Related: [[Project Status 2026-12-05]]

## Context
Headers are currently `TypedDict`s with `Annotated[int, "uint8"]` aliases. The issue: none of this is checked at runtime, and the current tests demonstrate it (they use keys that don't exist and still pass).

## Options

| | `TypedDict` (now) | `@dataclass(frozen=True, slots=True)` | `NamedTuple` | pydantic/attrs |
|---|---|---|---|---|
| Runtime validation | ❌ | ✅ in `__post_init__` | ❌ | ✅ |
| Attribute access (`msg.apid`) | ❌ `msg["APID"]` | ✅ | ✅ | ✅ |
| Immutable | ❌ | ✅ | ✅ | optional |
| Typo in field name | silent at runtime | `TypeError` immediately | `TypeError` | error |
| Extra dependency | no | no | no | **yes** (breaks "zero deps") |
| Speed / memory | ok | good with `slots` | best | slower |
| Good for JSON-like output | ✅ | via `asdict()` | `_asdict()` | ✅ |

## Proposed approach: frozen dataclasses with slots
- `StandardHeader`, `ExtendedHeader`, `DltMessage` as `@dataclass(frozen=True, slots=True)`.
- Optional fields → `str | None = None` (absence is explicit, not "key missing").
- Range checks (e.g. `0 <= mcnt <= 0xFF`) in `__post_init__` → tests can check that bad values raise.
- Keep `raw: bytes` (the original frame) on `DltMessage`, so the writer stores wire bytes unchanged.
- `_type_aliases.py` (`UInt8` etc.) adds little once validation exists; it's fine to drop it or keep it purely as documentation.

## Decision
_Pending._
