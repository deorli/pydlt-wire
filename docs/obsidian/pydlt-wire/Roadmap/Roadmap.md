---
tags: [pydlt-wire, roadmap]
updated: 2026-12-05
current_milestone: M1
---

# Roadmap

Back to [[pyDLT-wire Home]] · Architecture: [[Architecture Overview]]

```mermaid
gantt
    dateFormat YYYY-MM-DD
    axisFormat %b %Y
    section Done / in progress
    M0 Foundation            :done,   m0, 2025-12-21, 2026-03-27
    M1 Spec & data model     :active, m1, 2026-12-05, 14d
    section MVP (v0.1.0)
    M2 Header parser         :m2, after m1, 21d
    M3 Stream framer         :m3, after m2, 21d
    M4 .dlt storage          :m4, after m3, 14d
    M5 Serial capture + CLI  :m5, after m4, 21d
    M7 Release 0.1.0         :m7, after m5, 10d
    section After MVP
    M6 Verbose payload       :m6, after m7, 21d
    M8 TCP / v2 / extras     :m8, after m6, 30d
```
*Dates after M1 are rough planning estimates, not commitments.*

**MVP definition (v0.1.0):** plug in a UART adapter, run `pydlt_wire capture --port COM5 -o out.dlt`, and open `out.dlt` in DLT Viewer with correct messages.

---

## M0 — Foundation ✅ (~90 %)
Goal: a repo where writing and testing code is easy.

- [x] Repo on GitHub (`deorli/pydlt-wire`, branch `develop`), Apache-2.0 license
- [x] README with vision, features and logo
- [x] `pyproject.toml` with hatchling, `src/` layout, `dev` + `cli` extras
- [x] Ruff lint + format, pre-commit (quick tests on commit, full on push)
- [x] pytest set up; `test_version` checks `__version__` == pyproject version
- [x] CLI skeleton with typer (`--version`)
- [ ] **Commit & push local work.** The reflog shows no commits since the clone on 2025-12-21
- [ ] GitHub Actions CI: ruff + pytest on 3.10 / 3.12 / 3.14
- [ ] Enable mypy (it's commented out in `dev` extras)
- [ ] Single source of version (hatch can read `_version.py`, then the version test becomes trivial)

## M1 — Spec & data model 🟡 (started)
Goal: decide *what* is modelled, and model it correctly before parsing anything.

- [x] First draft of `BaseHeader` / `ExtendedHeader` (v2 style) + `MessageType` enum
- [x] First tests for types
- [ ] **Decide [[ADR-001 Protocol version]]** (v1 first vs v2 first)
- [ ] Decide [[ADR-002 Message data model]] (dataclass vs TypedDict)
- [ ] `protocol/constants.py`: header flags as `IntFlag`, `MessageType`, `LogLevel` (MTIN) enums, header sizes
- [ ] `errors.py`: exception hierarchy (`DltError` → `FramingError`, `HeaderError`, `StorageError`)
- [ ] Fix the issues listed in [[Project Status 2026-12-05#Issues found]]
- [ ] Align spec references (README says R24-11, docstrings say R22-11)

> [!example] Learning focus
> `enum.IntFlag`, `dataclasses(frozen=True, slots=True)`, what mypy checks and what runtime checks.

## M2 — Header parser (pure) ⬜
Goal: `parse_message(frame: bytes) -> DltMessage` for one complete frame.

- [ ] Parse header-type byte(s) → flags & version
- [ ] Parse standard header + optional fields (ECU, SEID, TMSP) driven by flags
- [ ] Parse extended header (MSIN → verbose/MSTP/MTIN, NOAR, APID, CTID)
- [ ] Payload as raw `bytes`
- [ ] Validation: truncated frame, LEN mismatch, unsupported version → `HeaderError`
- [ ] **Golden vectors**: capture or hand-build 5–10 real frames (hex) in `tests/data/`
- [ ] Tests per flag combination (`pytest.mark.parametrize`)

> [!example] Learning focus
> `struct.unpack_from` with offsets, byte order (`>` vs `<`), bit masking (`(msin >> 1) & 0b111`), parametrized tests.

## M3 — Stream framer ⬜
Goal: arbitrary byte chunks in, complete frames out, survives garbage.

- [ ] `Framer.feed(chunk) -> Iterator[bytes]` with internal `bytearray`
- [ ] Partial frame across chunks; many frames in one chunk
- [ ] Sanity checks + resync (skip byte, optional `DLS\x01` serial header)
- [ ] Stats: frames ok, bytes skipped, resync count
- [ ] Max frame size guard
- [ ] Tests: split every golden frame at every possible offset (great, cheap fuzzing)
- [ ] Optional: property-based tests with `hypothesis`

> [!example] Learning focus
> Generators (`yield`), `bytearray` vs `bytes` vs `memoryview`, state machines, property-based testing.

## M4 — `.dlt` storage ⬜
Goal: write files DLT Viewer opens; read them back.

- [ ] `protocol/storage.py`: encode/decode Storage Header (`DLT\x01`, sec, usec, ECU)
- [ ] `DltFileWriter` as a context manager, writes original frame bytes unchanged
- [ ] `DltFileReader` generator → (storage header, frame)
- [ ] Round-trip test: write → read → identical frames
- [ ] Manual check: open output in DLT Viewer ✔

> [!example] Learning focus
> Binary file IO, context managers (`__enter__/__exit__`), `pathlib`, `tmp_path` fixture.

## M5 — Serial capture + CLI ⬜ → MVP
Goal: the end-to-end promise of the README.

- [ ] `Source` protocol (`typing.Protocol`) + `SerialSource` (pyserial, `[serial]` extra)
- [ ] `FileSource` (replay a `.dlt` file through the pipeline, useful for testing without hardware)
- [ ] `Session`: source → framer → parser → sinks, injectable clock
- [ ] CLI: `capture`, `dump` (print messages), `info` (file stats)
- [ ] Graceful Ctrl+C, flush file on exit
- [ ] Test with a real board (or a loopback: a second script writes DLT frames to a virtual COM port)

> [!example] Learning focus
> `typing.Protocol` (duck typing with types), dependency injection, typer subcommands, signal handling.

## M6 — Verbose payload decoding ⬜
- [ ] Type info word parsing (BOOL, SINT/UINT 8–64, FLOA, STRG, RAWD)
- [ ] `decode_verbose(payload, noar, byte_order) -> list[Arg]`
- [ ] `dump` CLI shows decoded text like DLT Viewer
- [ ] Non-verbose: out of scope (needs FIBEX/ARXML). Show raw message ID + bytes only.

## M7 — Release 0.1.0 ⬜
- [ ] CI green on all Python versions, coverage report
- [ ] README usage examples that actually run
- [ ] CHANGELOG, semantic versioning
- [ ] Publish to TestPyPI → PyPI (Trusted Publishing from GitHub Actions)

## M8 — Later / ideas 💡
- [ ] TCP source (dlt-daemon port 3490)
- [ ] The *other* protocol version (see ADR-001)
- [ ] Segmented messages (v2 WSGM)
- [ ] Filters (by APID/CTID/level) in CLI
- [ ] Async API (`asyncio`) for multi-source capture
- [ ] Control messages (e.g. set log level) → sending, not only receiving
