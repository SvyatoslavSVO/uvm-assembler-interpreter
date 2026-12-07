"""Unit tests for Stage 2: encoding IR into 11-byte machine code."""

import unittest

from src.encoder import encode_instruction, encode_program, format_bytes
from src.isa import (
    COMMAND_SIZE_BYTES,
    Instruction,
    OP_LOAD_CONST,
    OP_MIN,
    OP_READ_MEM,
    OP_WRITE_MEM,
)

LOAD_CONST_INSTR = Instruction(opcode=OP_LOAD_CONST, field_b=257, field_c=56)
READ_MEM_INSTR = Instruction(opcode=OP_READ_MEM, field_b=438, field_c=372)
WRITE_MEM_INSTR = Instruction(opcode=OP_WRITE_MEM, field_b=176, field_c=348)
MIN_OP_INSTR = Instruction(
    opcode=OP_MIN, field_b=411, field_c=250, field_d=205
)

LOAD_CONST_BYTES = bytes(
    [0x2F, 0x01, 0x01, 0x00, 0x70, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00]
)
READ_MEM_BYTES = bytes(
    [0xEC, 0xB6, 0x01, 0x00, 0xE8, 0x02, 0x00, 0x00, 0x00, 0x00, 0x00]
)
WRITE_MEM_BYTES = bytes(
    [0xE1, 0xB0, 0x00, 0x00, 0xB8, 0x02, 0x00, 0x00, 0x00, 0x00, 0x00]
)
MIN_OP_BYTES = bytes(
    [0xC6, 0x9B, 0x01, 0x00, 0xF4, 0x01, 0x00, 0x34, 0x03, 0x00, 0x00]
)

UNKNOWN_OPCODE = 99
SPEC_PROGRAM_COUNT = 4


class TestStage2Encoder(unittest.TestCase):
    """Tests for 11-byte little-endian instruction encoding."""

    def test_encode_load_const(self) -> None:
        """Load-constant bytes match specification test (A=47, B=257, C=56)."""
        self.assertEqual(
            encode_instruction(LOAD_CONST_INSTR), LOAD_CONST_BYTES
        )

    def test_encode_read_mem(self) -> None:
        """Read-memory bytes match specification test (A=236, B=438, C=372)."""
        self.assertEqual(encode_instruction(READ_MEM_INSTR), READ_MEM_BYTES)

    def test_encode_write_mem(self) -> None:
        """Write-memory bytes match specification (A=225, B=176, C=348)."""
        self.assertEqual(encode_instruction(WRITE_MEM_INSTR), WRITE_MEM_BYTES)

    def test_encode_min_op(self) -> None:
        """Min() bytes match specification (A=198, B=411, C=250, D=205)."""
        self.assertEqual(encode_instruction(MIN_OP_INSTR), MIN_OP_BYTES)

    def test_encode_program_concatenation(self) -> None:
        """Program encoding concatenates all 11-byte instructions."""
        program = [
            LOAD_CONST_INSTR,
            READ_MEM_INSTR,
            WRITE_MEM_INSTR,
            MIN_OP_INSTR,
        ]
        encoded = encode_program(program)
        expected = (
            LOAD_CONST_BYTES
            + READ_MEM_BYTES
            + WRITE_MEM_BYTES
            + MIN_OP_BYTES
        )
        self.assertEqual(
            len(encoded), SPEC_PROGRAM_COUNT * COMMAND_SIZE_BYTES
        )
        self.assertEqual(encoded, expected)

    def test_format_bytes_matches_spec_style(self) -> None:
        """Formatted bytes string uses uppercase 0xXX comma-separated format."""
        expected = (
            "0x2F, 0x01, 0x01, 0x00, 0x70, 0x00, "
            "0x00, 0x00, 0x00, 0x00, 0x00"
        )
        self.assertEqual(format_bytes(LOAD_CONST_BYTES), expected)

    def test_unknown_opcode_raises_value_error(self) -> None:
        """Encoding an unknown opcode raises ValueError."""
        bad_instr = Instruction(opcode=UNKNOWN_OPCODE, field_b=1, field_c=2)
        with self.assertRaises(ValueError):
            encode_instruction(bad_instr)

    def test_min_without_field_d_raises_value_error(self) -> None:
        """Encoding min() without field D raises ValueError."""
        bad_min = Instruction(opcode=OP_MIN, field_b=1, field_c=2)
        with self.assertRaises(ValueError):
            encode_instruction(bad_min)


if __name__ == "__main__":
    unittest.main()
