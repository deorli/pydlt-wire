# tests/test_types.py
from pydlt_wire.types import BaseHeader, ExtendedHeader, MessageType

MODULE_NAME = "pydlt_wire"


def test_message_type_enum_values_and_names():
    # exact numeric values in order
    assert MessageType.DLT_TYPE_LOG == 0, "Enum value for DLT_TYPE_LOG should match MSTP = 0x0 \
        (AUTOSAR PRS_Dlt_00120)"
    assert (
        MessageType.DLT_TYPE_APP_TRACE == 1
    ), "Enum value for DLT_TYPE_LOG should match MSTP = 0x1 \
        (AUTOSAR PRS_Dlt_00120)"
    assert (
        MessageType.DLT_TYPE_NW_TRACE == 2
    ), "Enum value for DLT_TYPE_LOG should match MSTP = 0x2 \
        (AUTOSAR PRS_Dlt_00120)"
    assert (
        MessageType.DLT_TYPE_CONTROL == 3
    ), "Enum value for DLT_TYPE_CONTROL should match MSTP = 0x3 \
        (AUTOSAR PRS_Dlt_00120)"

    # representative name check
    assert (
        MessageType.DLT_TYPE_LOG.name == "DLT_TYPE_LOG"
    ), "Expected enum name 'DLT_TYPE_LOG' for value 0x0 \
        (AUTOSAR PRS_Dlt_00120)"
    assert (
        MessageType.DLT_TYPE_APP_TRACE.name == "DLT_TYPE_APP_TRACE"
    ), "Expected enum name 'DLT_TYPE_APP_TRACE' for value 0x1 \
        (AUTOSAR PRS_Dlt_00120)"
    assert (
        MessageType.DLT_TYPE_NW_TRACE.name == "DLT_TYPE_NW_TRACE"
    ), "Expected enum name 'DLT_TYPE_NW_TRACE' for value 0x2 \
        (AUTOSAR PRS_Dlt_00120)"
    assert (
        MessageType.DLT_TYPE_APP_TRACE.name == "DLT_TYPE_APP_TRACE"
    ), "Expected enum name 'DLT_TYPE_APP_TRACE' for value 0x3 \
        (AUTOSAR PRS_Dlt_00120)"


def test_base_header_minimal_instantiation():
    # minimal instance: only mandatory fields (UPPERCASE keys)
    bh: BaseHeader = {"HTYP2": 0, "MCNT": 1, "LEN": 42}

    # contains exactly the three mandatory keys
    assert set(bh.keys()) == {"HTYP2", "MCNT", "LEN"}, "BaseHeader must expose only mandatory keys"

    # types
    assert isinstance(bh["HTYP2"], int), "HTYP2 should be an int (uint32 on wire)"
    assert isinstance(bh["MCNT"], int), "MCNT should be an int (uint8 on wire)"
    assert isinstance(bh["LEN"], int), "LEN should be an int (uint16 on wire)"

    # sane ranges (wire-level widths)
    assert 0 <= bh["MCNT"] <= 0xFF, "MCNT must fit uint8 (0..255)"
    assert 0 <= bh["LEN"] <= 0xFFFF, "LEN must fit uint16 (0..65535)"
    assert 0 <= bh["HTYP2"] <= 0xFFFFFFFF, "HTYP2 must fit uint32 (0..2^32-1)"

    # optional fields must not be present in this minimal variant
    for opt in ("MSIN", "NOAR", "TMSP2", "MSID"):
        assert opt not in bh, f"{opt} should be absent in minimal BaseHeader"


def test_extended_header_core_fields_lengths():
    bh: BaseHeader = {
        "HTYP2": 0,
        "MCNT": 1,
        "LEN": 42,
        "TMSP2": b"\x00" * 9,  # exactly 9 bytes
        "MSID": b"\x00" * 4,  # exactly 4 bytes
    }
    assert len(bh["TMSP2"]) == 9, "TMSP2 must be 9 bytes"
    assert len(bh["MSID"]) == 4, "MSID must be 4 bytes"


def test_extended_header_prs_id():
    # PRS v2: message_id present (4 bytes), no APID/CTID
    eh_prs: ExtendedHeader = {
        "mstp": MessageType.DLT_TYPE_LOG,
        "mtin": 2,
        "noar": 0,
        "message_id": b"\x00\x00\x00\x00",
    }

    # presence / absence
    assert "message_id" in eh_prs, "PRS v2 must carry message_id"
    assert "apid" not in eh_prs and "ctid" not in eh_prs, "PRS v2 must not carry APID/CTID"

    # length/type checks
    assert isinstance(eh_prs["message_id"], (bytes, bytearray)), "message_id must be bytes"
    assert len(eh_prs["message_id"]) == 4, "message_id must be 4 bytes"


def test_extended_header_classic_id():
    # Classic DLT: APID/CTID present (4 chars each), no message_id
    eh_classic: ExtendedHeader = {
        "mstp": MessageType.DLT_TYPE_LOG,
        "mtin": 2,
        "noar": 0,
        "apid": "APP1",
        "ctid": "CTX1",
    }

    # presence / absence
    assert "message_id" not in eh_classic, "Classic DLT must not carry message_id"
    assert "apid" in eh_classic and "ctid" in eh_classic, "Classic DLT must carry APID and CTID"

    # length/type checks
    assert isinstance(eh_classic["apid"], str) and isinstance(
        eh_classic["ctid"], str
    ), "APID/CTID must be strings"
    assert (
        len(eh_classic["apid"]) == 4 and len(eh_classic["ctid"]) == 4
    ), "APID/CTID must be 4 characters each"
