"""Unit tests for Stage 1: algebraic parser and IR CLI output."""

import contextlib
import io
import unittest
from pathlib import Path

from src.assembler import EXIT_SUCCESS, assemble_to_ir, main
from src.isa import (
    Instruction,
    MAX_ADDR_VALUE,
    MAX_CONST_VALUE,
    OP_LOAD_CONST,
    OP_MIN,
    OP_READ_MEM,
    OP_WRITE_MEM,
)
from src.parser import parse_program

SPEC_PROGRAM_PATH = Path(__file__).parent / "programs" / "spec_tests.asm"
OVERFLOW_STEP = 1

EXPECTED_SPEC_IR = [
    Instruction(opcode=OP_LOAD_CONST, field_b=257, field_c=56),
    Instruction(opcode=OP_READ_MEM, field_b=438, field_c=372),
    Instruction(opcode=OP_WRITE_MEM, field_b=176, field_c=348),
    Instruction(opcode=OP_MIN, field_b=411, field_c=250, field_d=205),
]

EXPECTED_TEST_MODE_OUTPUT = "\n".join(
    [
        "A=47, B=257, C=56",
        "A=236, B=438, C=372",
        "A=225, B=176, C=348",
        "A=198, B=411, C=250, D=205",
    ]
)


class TestStage1AssemblerIR(unittest.TestCase):
    """Tests for parsing algebraic assembly into UVM IR."""

    def test_spec_program_fields(self) -> None:
        """All 4 specification instructions parse to exact expected fields."""
        instructions = assemble_to_ir(SPEC_PROGRAM_PATH)
        self.assertEqual(instructions, EXPECTED_SPEC_IR)

    def test_cli_test_mode_output(self) -> None:
        """CLI --test prints fields and values matching the specification."""
        buffer = io.StringIO()
        with contextlib.redirect_stdout(buffer):
            code = main(
                [str(SPEC_PROGRAM_PATH), "unused.bin", "--test"]
            )
        self.assertEqual(code, EXIT_SUCCESS)
        self.assertEqual(
            buffer.getvalue().strip(), EXPECTED_TEST_MODE_OUTPUT
        )

    def test_ignores_blank_lines_and_comments(self) -> None:
        """Blank lines and inline comments are skipped during parsing."""
        source = "\n  # full line comment\nmem[1] = 2  # trailing\n\n"
        instructions = parse_program(source)
        expected = [Instruction(opcode=OP_LOAD_CONST, field_b=1, field_c=2)]
        self.assertEqual(instructions, expected)

    def test_invalid_syntax_raises_value_error(self) -> None:
        """Malformed assembly lines raise a descriptive ValueError."""
        with self.assertRaises(ValueError):
            parse_program("invalid instruction")

    def test_out_of_range_const_raises_value_error(self) -> None:
        """Constants exceeding 24 bits are rejected."""
        too_large = MAX_CONST_VALUE + OVERFLOW_STEP
        with self.assertRaises(ValueError):
            parse_program(f"mem[1] = {too_large}")

    def test_out_of_range_address_raises_value_error(self) -> None:
        """Addresses exceeding 25 bits are rejected."""
        too_large = MAX_ADDR_VALUE + OVERFLOW_STEP
        with self.assertRaises(ValueError):
            parse_program(f"mem[{too_large}] = 1")


if __name__ == "__main__":
    unittest.main()
