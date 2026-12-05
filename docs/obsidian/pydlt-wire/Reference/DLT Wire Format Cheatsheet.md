---
tags: [pydlt-wire, reference]
updated: 2026-12-05
---

# DLT Wire Format Cheatsheet (v1)

Back to [[pyDLT-wire Home]] · Decision context: [[ADR-001 Protocol version]]

> [!warning] Verify before coding
> This is a memory aid, written from the PRS (R20-11, v1) and COVESA dlt-daemon conventions. Always confirm bit positions and sizes against the spec PDF, and cite the requirement ID in your code/tests.

## Message on the wire

```
[Serial header "DLS\x01"]  ← optional, serial links only (sync aid)
[Standard header]          4 bytes + optional fields
[Extended header]          10 bytes, only if UEH=1
[Payload]                  LEN - headers
```

## Standard header (always big-endian)

| Offset | Size | Field | Notes |
|---|---|---|---|
| 0 | 1 | HTYP | flags, see below |
| 1 | 1 | MCNT | message counter, wraps 255→0 |
| 2 | 2 | LEN | **total** length of std + ext header + payload (no storage/serial header) |
| +  | 4 | ECU | if WEID |
| +  | 4 | SEID | if WSID |
| +  | 4 | TMSP | if WTMS, units of 0.1 ms |

**HTYP bits:** `0 UEH` (use extended header) · `1 MSBF` (payload big-endian) · `2 WEID` · `3 WSID` · `4 WTMS` · `5–7 VERS` (version number)

## Extended header (10 bytes)

| Size | Field | Notes |
|---|---|---|
| 1 | MSIN | bit 0 VERB (verbose), bits 1–3 MSTP (message type), bits 4–7 MTIN (subtype, e.g. log level) |
| 1 | NOAR | number of arguments |
| 4 | APID | application ID, ASCII, padded with `\0` |
| 4 | CTID | context ID, ASCII, padded with `\0` |

MSTP: 0 LOG · 1 APP_TRACE · 2 NW_TRACE · 3 CONTROL
MTIN for LOG: 1 FATAL · 2 ERROR · 3 WARN · 4 INFO · 5 DEBUG · 6 VERBOSE

## Storage header (in `.dlt` files, little-endian)

| Size | Field |
|---|---|
| 4 | pattern `b"DLT\x01"` |
| 4 | seconds (unix epoch) |
| 4 | microseconds |
| 4 | ECU ID |

File = repeated `[storage header][original message bytes]`.

## Handy Python

```python
import struct
htyp, mcnt, length = struct.unpack_from(">BBH", frame, 0)
ueh  = bool(htyp & 0x01)
vers = (htyp >> 5) & 0b111
```
