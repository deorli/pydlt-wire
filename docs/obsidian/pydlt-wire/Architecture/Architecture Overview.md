---
tags: [pydlt-wire, architecture]
updated: 2026-12-05
status: proposed
---

# Architecture Overview

Back to [[pyDLT-wire Home]] · See also [[Roadmap]], [[DLT Wire Format Cheatsheet]]

## 1. The core idea: a pipeline of small, separate layers

The README already promises "clean separation of IO / Framer / Parser". Here's what that means concretely:

```mermaid
flowchart LR
    subgraph IO["① Transport (IO)"]
        S1[SerialSource<br/>pyserial]
        S2[FileSource<br/>replay .dlt]
        S3[TcpSource<br/>later]
    end
    subgraph CORE["Pure core: no IO, 100% unit-testable"]
        F["② Framer<br/>bytes stream → frames"]
        P["③ Parser<br/>frame → DltMessage"]
        D["④ Payload decoder<br/>(optional, verbose args)"]
    end
    subgraph OUT["⑤ Sinks"]
        W[DltFileWriter<br/>+ Storage Header]
        C[Console / callback]
    end
    S1 & S2 & S3 -- "chunks: bytes" --> F
    F -- "frame: bytes" --> P
    P -- "DltMessage" --> D
    P -- "DltMessage" --> W & C
    R["⑥ Session / pipeline<br/>wires it together, stamps receive time"] -.-> IO & CORE & OUT
    CLI["⑦ CLI (typer)"] --> R
```

**Why this split?** Each layer has exactly one reason to change:

| Layer | Knows about | Does NOT know about | Input → Output |
|---|---|---|---|
| ① Transport | ports, baud rates, sockets, files | DLT at all | → `bytes` chunks (arbitrary size) |
| ② Framer | where one message ends (LEN field, sync pattern) | what fields mean | `bytes` chunks → complete frames |
| ③ Parser | header layout, flags, endianness | where bytes came from | one frame → `DltMessage` |
| ④ Payload decoder | verbose argument type info | transport, files | raw payload → typed args |
| ⑤ Sinks | output formats (`.dlt`, console) | serial ports | `DltMessage` → side effect |
| ⑥ Session | how to connect the above | byte layouts | orchestration |
| ⑦ CLI | user options | protocol internals | argv → session |

> [!tip] The rule that makes this work
> **②, ③ and ④ never do IO.** They take bytes and return objects. That means you can test 90 % of the library with hand-written byte strings, without any hardware attached.

## 2. Data flow for one message (serial capture)

```mermaid
sequenceDiagram
    participant UART as SerialSource
    participant FR as Framer
    participant PA as Parser
    participant SE as Session
    participant WR as DltFileWriter
    UART->>FR: feed(b"...partial...")
    Note over FR: buffer holds bytes,<br/>LEN not complete yet → yields nothing
    UART->>FR: feed(b"...rest + start of next...")
    FR-->>SE: frame #1 (exact LEN bytes)
    SE->>PA: parse(frame)
    PA-->>SE: DltMessage
    SE->>WR: write(msg, recv_time, ecu)
    Note over WR: prepends Storage Header<br/>"DLT\x01" + sec + usec + ECU
```

Important detail: the **receive timestamp** for the Storage Header comes from the host clock when the frame is complete. It is *not* the ECU's TMSP field. The Session owns that clock (inject it, so tests can use a fake clock).

## 3. Key design points per layer

### ② Framer: the hardest part to get right
- Holds a `bytearray` buffer; `feed(chunk)` appends, then yields every complete frame.
- Must handle: **partial frames**, **several frames in one chunk**, **garbage / lost bytes** on UART.
- Framing by LEN alone is fragile on serial. If one byte is lost, every following length is read from the wrong offset. Plan a **resync strategy**:
  - optional serial sync header (`DLS\x01`, used by COVESA dlt-daemon on serial links), and/or
  - sanity checks (version bits, `LEN ≥ minimum header size`, `LEN ≤ max`) → skip 1 byte and retry.
- Report problems as **counters/events**, not exceptions. A capture tool must never die on one bad frame.
- Performance: avoid re-copying the buffer on every frame. Use `del buf[:n]` or a read index, and `memoryview` for slicing.

### ③ Parser: pure functions
- `parse_message(frame: bytes) -> DltMessage`
- Uses `struct` with explicit byte order. In v1 the headers are big-endian, and the payload order is selected by the MSBF flag.
- Version dispatch: read the version bits → `parse_v1` / `parse_v2`. See [[ADR-001 Protocol version]].
- Payload stays **raw bytes** by default (README promise: "expose raw payload first").

### ⑤ Storage
- `DltFileWriter` (context manager, `with DltFileWriter(path) as w:`) writes Storage Header + original frame bytes **unchanged**. Never re-serialize parsed fields; keep the wire bytes. That guarantees lossless files.
- `DltFileReader` (generator) is needed anyway for round-trip tests, and it doubles as a `FileSource` for replay.

### Errors (`errors.py`)
One small hierarchy so users can `except DltError`:
```
DltError
├── FramingError      (bad length, resync needed)
├── HeaderError       (unsupported version, truncated header)
└── StorageError      (bad storage header in .dlt file)
```

## 4. Target package layout

```
src/pydlt_wire/
├── __init__.py          # public API re-exports only
├── _version.py
├── errors.py            # exception hierarchy
├── protocol/            # pure: constants & byte layouts
│   ├── constants.py     # HTYP flags (IntFlag), MSTP/MTIN enums, sizes
│   ├── message.py       # DltMessage, headers (see ADR-002)
│   ├── parse_v1.py
│   ├── parse_v2.py      # if/when v2
│   └── storage.py       # Storage Header encode/decode
├── framing/
│   └── framer.py        # stream → frames, resync, stats
├── payload/
│   └── verbose.py       # typed argument decoding (M6)
├── io/
│   ├── base.py          # Source Protocol (typing.Protocol)
│   ├── serial.py        # needs pyserial → optional extra
│   └── file.py
├── sinks/
│   └── dlt_file.py      # DltFileWriter / Reader
├── session.py           # pipeline wiring
└── cli/
    └── main.py
```

Mapping to what exists today: `types.py` → becomes `protocol/message.py` + `protocol/constants.py`. `_type_aliases.py` can likely go away (see [[ADR-002 Message data model]]). `config.py` is empty, so delete it until there's a real need.

## 5. Design rules (the project's "constitution")

1. **Core has zero runtime dependencies.** `pyserial` → `[serial]` extra, `typer/rich` → `[cli]` extra.
2. **No IO in protocol/framing/payload.** Bytes in, objects out.
3. **Never lose bytes.** Writer stores original frames; framer counts what it skips.
4. **Spec-traceable.** Every constant/field cites the PRS section or requirement ID (you already started this in test messages, which is great).
5. **Typed public API.** Run mypy in CI (it would already have caught bugs in the current tests, see [[Project Status 2026-12-05]]).
6. **Golden test vectors.** Real captured frames as hex in `tests/data/`, used across parser/framer/storage tests.
