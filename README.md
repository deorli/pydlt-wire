<h1 align="center">
  <img width="300" src="docs/img/pyDLT_wire.png#gh-dark-mode-only" alt="pydlt_wire">
  <img width="300" src="docs/img/pyDLT_wire.png#gh-light-mode-only" alt="pydlt_wire">
</h1>
<p align="center">
  <p align="center"><b>Spec-driven, wire-level AUTOSAR DLT receiver for Python</b>: Capture DLT over serial/TCP, parse headers, and archive streams to <code>.dlt</code> files.</p>
</p>

<h4 align="center">
  <a href="https://github.com/deorli/pydlt-wire/blob/main/LICENSE">
    <img src="https://img.shields.io/badge/license-Apache--2.0-blue.svg" alt="Apache-2.0" />
  </a>
  <a href="https://pypi.org/project/pydlt-wire/">
    <img src="https://img.shields.io/pypi/v/pydlt-wire.svg" alt="PyPI version" />
  </a>
  <a href="https://github.com/deorli/pydlt-wire/graphs/commit-activity">
    <img src="https://img.shields.io/github/commit-activity/m/deorli/pydlt-wire" alt="git commit activity" />
  </a>
</h4>

## Introduction

**pyDLT_wire** is the open-source, wire-level Diagnostic Log & Trace (DLT) library focused on **on-wire protocol handling**: framing and parsing messages as they arrive over **UART/USB-CDC** (TCP adapters later), and **persisting captured traffic into `.dlt` files** using proper **DLT Storage Headers**.

This project aligns with **AUTOSAR “Log and Trace Protocol Specification (PRS)”, release R24-11 (Nov 2024)**. It is not affiliated with AUTOSAR.

## Features

### Wire-level DLT

- **Deterministic framing** via Base Header total length.
- **Header parsing**: Base → optional extras (ECU-ID, Session-ID, Timestamp) → Extended (MSIN, APID, CTID) → payload.
- **Verbose / non-verbose**: expose raw payload first; optional typed-argument decoding.

### Recording to `.dlt` files

- **DLT Storage Writer**: write each framed message with a **per-message Storage Header** (epoch seconds/microseconds + ECU).
- Output opens in common DLT viewers/tools.

### Developer-friendly

- **Serial-first** (UART/USB-CDC) with minimal deps (e.g. `pyserial`).
- **Streaming-oriented**: buffered `bytearray` + low copying.
- **Typed Python API** and clean separation of IO / Framer / Parser.

### Development Setup

To set up a local development environment, create a virtual environment and install all development dependencies:

```py
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev,cli]"
pre-commit install
```

**This will:**
- Create an isolated Python environment in .venv/
- Install the package in editable mode along with development extras (.[dev])
- Set up pre-commit hooks to automatically run linting and formatting checks before each commit
