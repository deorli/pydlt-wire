from __future__ import annotations

from enum import IntEnum
from typing import TypedDict

from pydlt_wire._type_aliases import Byte4, Byte9, UInt8, UInt16, UInt32

try:
    # Python 3.11+
    from typing import NotRequired
except ImportError:
    # Python 3.10
    from typing_extensions import NotRequired


class BaseHeader(TypedDict, total=False):
    """
    AUTOSAR DLT / PRS v2 Base Header (R22-11 § 5.1.1)
      HTYP2 -> MCNT -> LEN -> [MSIN] -> [NOAR] -> [TMSP2] -> [MSID]

    Field widths:
      - HTYP2 : uint32   (header-type flags, indicate presence of optional fields)
      - MCNT  : uint8    (message counter)
      - LEN   : uint16   (total message length incl. headers)
      - MSIN  : uint8    (message info: MSTP/MTIN packed into bits)
      - NOAR  : uint8    (number of arguments)
      - TMSP2 : 9 bytes  (timestamp, version 2)
      - MSID  : 4 bytes  (message ID)
    Note: Presence of MSIN/NOAR/TMSP2/MSID depends on HTYP2 flags.
    """

    # Mandatory fields
    HTYP2: UInt32
    MCNT: UInt8
    LEN: UInt16

    # Optional fields (presence controlled by HTYP2)
    MSIN: NotRequired[UInt8]
    NOAR: NotRequired[UInt8]
    TMSP2: NotRequired[Byte9]
    MSID: NotRequired[Byte4]


class ExtendedHeader(TypedDict, total=False):
    """
    AUTOSAR DLT / PRS v2 Extension Header (R22-11 § 5.1.2)

    This structure models all *optional* fields that can appear after the Base Header.
    Each field is only present when its corresponding bit in the HTYP2 flag word
    (Base Header) is set:

        Bit 2  → WEID   → `ecu_id`
        Bit 3  → WACID  → `apid`, `ctid`
        Bit 4  → WSID   → `session_id`
        Bit 8  → WSFLN  → `source_file`, `line_number`
        Bit 9  → WTGS   → `tags`
        Bit 10 → WPVL   → `privacy_level`
        Bit 11 → WSGM   → `segmentation`

    All lengths below are derived directly from the protocol specification.
    Strings are ASCII or UTF-8 (no NUL termination).  Fields are ordered exactly
    as defined in Figure 9 of § 5.1.2.

    Fields:
      - ecu_id: str (len ≤ 255)
          Optional ECU identifier; preceded on the wire by one uint8 length byte.
          Present if HTYP2.WEID == 1.

      - apid: str (len ≤ 255)
          Application ID; first part of WACID block (see § 5.1.2.2).

      - ctid: str (len ≤ 255)
          Context ID; second part of WACID block.

      - session_id: uint32
          32-bit Session ID (no length byte); present if HTYP2.WSID == 1.

      - source_file: str (len ≤ 255)
          UTF-8 source-file identifier; length prefix 1 byte.

      - line_number: uint32
          32-bit line number corresponding to `source_file`.

      - tags: list[str]
          Optional list of ASCII tags; on wire:
              NOTG (uint8 count) + for each tag {len (uint8) + ASCII bytes}.

      - privacy_level: uint8
          One-byte privacy classification; meaning application-defined.

      - segmentation: NotRequired[dict[str, int | bytes]]
          Segmentation info (§ 5.1.2.7):
              { "frame_type": 0..3, "total_length"/"sequence_counter"/"abort_reason": int }
          Only present if HTYP2.WSGM == 1.

    Notes:
      * Every field in this structure is optional; the actual header consists only of
        those fields whose indicator bits in HTYP2 are set.
      * On-wire layout always follows the order of bits in HTYP2 (§ 5.1.2.16).
      * Maximum individual string length = 255 bytes due to 8-bit length prefix.
      * `segmentation` details differ by frame type (First/Consecutive/Last/Abort);
        see § 5.1.2.7 for full bit-level definition.
    """

    ECU: NotRequired[str]
    APID: NotRequired[str]
    CTID: NotRequired[str]
    SEID: NotRequired[UInt32]
    FINA: NotRequired[str]
    LINR: NotRequired[UInt32]
    TAGS: NotRequired[list[str]]
    PRLV: NotRequired[UInt8]
    SGMT: NotRequired[dict[str, int | bytes]]


class MessageType(IntEnum):
    """DLT Message Type (MSTP field in MSIN (Message Info) -> (Base Header)."""

    DLT_TYPE_LOG = 0  # Standard log message
    DLT_TYPE_APP_TRACE = 1  # Application trace
    DLT_TYPE_NW_TRACE = 2  # Network trace
    DLT_TYPE_CONTROL = 3  # Control message
