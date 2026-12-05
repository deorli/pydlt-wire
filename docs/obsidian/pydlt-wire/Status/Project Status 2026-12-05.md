---
tags: [pydlt-wire, status, review]
date: 2026-12-05
---

# Project Status — 2026-12-05

Back to [[pyDLT-wire Home]] · [[Roadmap]]

## Snapshot

| Item | State |
|---|---|
| Version | `0.0.1` |
| Python target / local | `>=3.10` / 3.14 |
| Source files with logic | `types.py` (data model draft), `cli/main.py` (`--version` only) |
| Empty files | `errors.py`, `config.py`, `cli/__init__.py` |
| Tests | 6 tests, **all pass** (checked 2026-12-05) |
| Last code change | 2026-03-27 (`test_types.py`) |
| Git | Cloned 2025-12-21 on `develop`; **no local commits in the reflog since then** → recent work is probably uncommitted. Check `git status` |
| Wire-level features (frame/parse/store) | **0 %** |

## What's genuinely good ✅
- Professional tooling from day one: `src/` layout, hatchling, ruff, pre-commit with quick/full test stages.
- Optional extras (`cli`) keep the core dependency-free, which is the right instinct.
- The version-consistency test is a neat idea.
- Test assertion messages cite the spec (`PRS_Dlt_00120`). Keep doing this, it's what "spec-driven" means.
- Docstrings document field widths and flag bits. Good habit.

## Issues found

> [!warning] 1. Spec version conflict (most important)
> The **README** describes DLT **v1** fields (standard header with ECU-ID/Session-ID/Timestamp extras, extended header with MSIN/APID/CTID).
> `types.py` models DLT **v2** (`HTYP2`, `TMSP2`, `MSID`, R22-11 §5.1.x).
> These are different wire formats. → [[ADR-001 Protocol version]]

> [!bug] 2. Tests pass, but they don't test the library
> `TypedDict` has **no runtime checks**: it's a plain `dict` at runtime. So:
> - `test_extended_header_prs_id` uses keys `mstp`, `mtin`, `message_id` and `test_extended_header_classic_id` uses `apid`, `ctid`. **None of these exist** in `ExtendedHeader` (its keys are `ECU`, `APID`, `CTID`, …). The tests still pass.
> - The tests check dict literals they just built themselves (`len(b"\x00"*9) == 9`). They can never fail.
>
> **Lesson:** a type annotation is a promise for the *type checker*, not a runtime check. mypy would flag these. Real tests should call *your* code (e.g. a parser) and check its output. → [[ADR-002 Message data model]]

> [!bug] 3. `total=False` contradicts "mandatory fields"
> `class BaseHeader(TypedDict, total=False)` makes **every** key optional, including `HTYP2/MCNT/LEN` marked as "Mandatory". The usual pattern is `total=True` (default) plus `NotRequired[...]` only on optional keys. `NotRequired` inside a `total=False` class has no effect.

> [!bug] 4. Copy-paste error in enum test
> The last assertion in `test_message_type_enum_values_and_names` checks `DLT_TYPE_APP_TRACE` again with the message "value 0x3". It should check `DLT_TYPE_CONTROL`. Also, three messages say "DLT_TYPE_LOG" for values 1 and 2.

> [!bug] 5. Missing dependency on Python 3.10
> `types.py` falls back to `typing_extensions` on 3.10 (for `NotRequired`), but `typing_extensions` isn't in `dependencies`. On 3.10 `import pydlt_wire.types` would fail. (Note: `Annotated` has been in `typing` since 3.9, so that fallback in `_type_aliases.py` is unnecessary.)

> [!note] 6. Smaller things
> - `test_extended_header_core_fields_lengths` actually tests `BaseHeader` → rename.
> - `ExtendedHeader` docstring names (`ecu_id`, `apid`, `session_id`) ≠ actual keys (`ECU`, `APID`, `SEID`).
> - Docstrings cite **R22-11**; README/project say **R24-11**.
> - `pydlt_wire` console script crashes with `ImportError` if `[cli]` extra isn't installed → catch it and print a hint.
> - `.pytest_cache` still records an old failure of `test_base_header_minimal_instantiation`; it now passes, so the cache is just stale.

## Quick wins
Small, independent tasks, good for getting back into the code after the break:
- [ ] `git status` → commit what's there (message e.g. `wip: header types draft + tests`)
- [ ] Fix #4 (enum test copy-paste)
- [ ] Fix #5 (add `typing_extensions; python_version<'3.11'` or drop the fallback)
- [ ] Uncomment `mypy` in dev extras, run `mypy src tests`, read what it says about #2
- [ ] Delete empty `config.py`
- [ ] Add GitHub Actions CI (ruff + pytest)

## Progress by milestone

| Milestone | Progress |
|---|---|
| M0 Foundation | ██████████░ ~90 % |
| M1 Spec & data model | ███░░░░░░░░ ~25 % |
| M2–M8 | not started |
