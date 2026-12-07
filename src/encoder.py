"""Binary machine-code encoder for UVM Variant 15 instructions."""

from src.isa import (
    COMMAND_SIZE_BYTES,
    Instruction,
    MAX_ADDR_VALUE,
    MAX_CONST_VALUE,
    OP_LOAD_CONST,
    OP_MIN,
    OP_READ_MEM,
    OP_WRITE_MEM,
    SHIFT_A,
    SHIFT_B,
    SHIFT_C,
    SHIFT_D,
    validate_field,
)

BYTE_ORDER = "little"


def _validate_instruction(instruction: Instruction) -> None:
    """Validate opcode and numeric ranges of an IR instruction."""
    validate_field(instruction.field_b, MAX_ADDR_VALUE, "B")
    if instruction.opcode == OP_LOAD_CONST:
        validate_field(instruction.field_c, MAX_CONST_VALUE, "C")
        return
    if instruction.opcode in (OP_READ_MEM, OP_WRITE_MEM):
        validate_field(instruction.field_c, MAX_ADDR_VALUE, "C")
        return
    if instruction.opcode == OP_MIN:
        validate_field(instruction.field_c, MAX_ADDR_VALUE, "C")
        if instruction.field_d is None:
            raise ValueError("Instruction min() requires field D")
        validate_field(instruction.field_d, MAX_ADDR_VALUE, "D")
        return
    raise ValueError(f"Unsupported opcode: {instruction.opcode}")


def encode_instruction(instruction: Instruction) -> bytes:
    """Encode a single IR instruction into 11 little-endian bytes."""
    _validate_instruction(instruction)
    word = (
        (instruction.opcode << SHIFT_A)
        | (instruction.field_b << SHIFT_B)
        | (instruction.field_c << SHIFT_C)
    )
    if instruction.opcode == OP_MIN and instruction.field_d is not None:
        word |= instruction.field_d << SHIFT_D
    return word.to_bytes(COMMAND_SIZE_BYTES, byteorder=BYTE_ORDER)


def encode_program(instructions: list[Instruction]) -> bytes:
    """Encode a sequence of IR instructions into raw machine code."""
    return b"".join(
        encode_instruction(instruction) for instruction in instructions
    )


def format_bytes(raw: bytes) -> str:
    """Format raw command bytes as hex list matching UVM specification."""
    return ", ".join(f"0x{byte:02X}" for byte in raw)
