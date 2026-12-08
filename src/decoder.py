"""Binary machine-code decoder for UVM Variant 15 instructions."""

from src.isa import (
    COMMAND_SIZE_BYTES,
    Instruction,
    MAX_ADDR_VALUE,
    MAX_CONST_VALUE,
    MAX_OPCODE_VALUE,
    OP_LOAD_CONST,
    OP_MIN,
    OP_READ_MEM,
    OP_WRITE_MEM,
    SHIFT_A,
    SHIFT_B,
    SHIFT_C,
    SHIFT_D,
)

BYTE_ORDER = "little"


def decode_instruction(raw: bytes) -> Instruction:
    """Decode an 11-byte little-endian command into an IR Instruction."""
    if len(raw) != COMMAND_SIZE_BYTES:
        raise ValueError(
            f"Expected {COMMAND_SIZE_BYTES} bytes, got {len(raw)}"
        )
    word = int.from_bytes(raw, byteorder=BYTE_ORDER)
    opcode = (word >> SHIFT_A) & MAX_OPCODE_VALUE
    field_b = (word >> SHIFT_B) & MAX_ADDR_VALUE
    if opcode == OP_LOAD_CONST:
        field_c = (word >> SHIFT_C) & MAX_CONST_VALUE
        return Instruction(opcode=opcode, field_b=field_b, field_c=field_c)
    if opcode in (OP_READ_MEM, OP_WRITE_MEM):
        field_c = (word >> SHIFT_C) & MAX_ADDR_VALUE
        return Instruction(opcode=opcode, field_b=field_b, field_c=field_c)
    if opcode == OP_MIN:
        field_c = (word >> SHIFT_C) & MAX_ADDR_VALUE
        field_d = (word >> SHIFT_D) & MAX_ADDR_VALUE
        return Instruction(
            opcode=opcode, field_b=field_b, field_c=field_c, field_d=field_d
        )
    raise ValueError(f"Unknown opcode in machine code: {opcode}")
