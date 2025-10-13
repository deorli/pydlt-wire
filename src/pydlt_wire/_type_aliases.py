# src/pydlt_wire/_type_aliases.py
from __future__ import annotations

try:
    # Python 3.11+
    from typing import Annotated
except ImportError:
    # Python 3.10
    from typing_extensions import Annotated

# Numeric widths (runtime= int; width in the annotation only)
UInt8 = Annotated[int, "uint8"]
UInt16 = Annotated[int, "uint16"]
UInt32 = Annotated[int, "uint32"]
UInt64 = Annotated[int, "uint64"]

# Fixed-size byte buffers (use bytes here, not UInt8)
Byte4 = Annotated[bytes, "len=4"]  # e.g., MSID
Byte9 = Annotated[bytes, "len=9"]  # e.g., TMSP2

__all__ = ["UInt8", "UInt16", "UInt32", "UInt64", "Byte4", "Byte9"]
