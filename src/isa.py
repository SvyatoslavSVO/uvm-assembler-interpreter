"""Instruction set architecture constants and IR model for UVM Variant 15."""

from dataclasses import dataclass

COMMAND_SIZE_BYTES = 11

OP_LOAD_CONST = 47
OP_READ_MEM = 236
OP_WRITE_MEM = 225
OP_MIN = 198

OPCODE_BIT_WIDTH = 8
ADDR_BIT_WIDTH = 25
CONST_BIT_WIDTH = 24

SHIFT_A = 0
SHIFT_B = 8
SHIFT_C = 33
SHIFT_D = 58

MIN_FIELD_VALUE = 0
MAX_OPCODE_VALUE = (1 << OPCODE_BIT_WIDTH) - 1
MAX_ADDR_VALUE = (1 << ADDR_BIT_WIDTH) - 1
MAX_CONST_VALUE = (1 << CONST_BIT_WIDTH) - 1


@dataclass(frozen=True)
class Instruction:
    """Intermediate representation of a single UVM instruction."""

    opcode: int
    field_b: int
    field_c: int
    field_d: int | None = None

    def format_fields(self) -> str:
        """Format instruction fields as specified in the UVM tests."""
        parts = [
            f"A={self.opcode}",
            f"B={self.field_b}",
            f"C={self.field_c}",
        ]
        if self.field_d is not None:
            parts.append(f"D={self.field_d}")
        return ", ".join(parts)


def validate_field(value: int, max_value: int, field_name: str) -> int:
    """Ensure a numeric instruction field fits within its bit width."""
    if value < MIN_FIELD_VALUE or value > max_value:
        raise ValueError(
            f"Field {field_name}={value} is out of range "
            f"[{MIN_FIELD_VALUE}, {max_value}]"
        )
    return value
