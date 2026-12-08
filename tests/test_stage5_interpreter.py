"""Unit tests for Stage 5: core interpreter, memory ops, and CSV CLI."""

import csv
import tempfile
import unittest
from pathlib import Path

from src.encoder import encode_program
from src.interpreter import (
    EXIT_SUCCESS,
    Interpreter,
    main,
    parse_address_range,
)
from src.isa import (
    Instruction,
    OP_LOAD_CONST,
    OP_MIN,
    OP_READ_MEM,
    OP_WRITE_MEM,
)

EXPECTED_CSV_ROWS = [
    ["address", "value"],
    ["200", "42"],
    ["201", "42"],
    ["202", "42"],
]


class TestStage5Interpreter(unittest.TestCase):
    """Tests for interpreter execution loop, memory ops, and CSV dump."""

    def test_load_read_write_execution(self) -> None:
        """Load, read, and write instructions update unified memory."""
        program = [
            Instruction(opcode=OP_LOAD_CONST, field_b=200, field_c=42),
            Instruction(opcode=OP_READ_MEM, field_b=201, field_c=200),
            Instruction(opcode=OP_WRITE_MEM, field_b=201, field_c=202),
        ]
        interpreter = Interpreter()
        interpreter.run(encode_program(program))
        self.assertEqual(interpreter.memory.read(200), 42)
        self.assertEqual(interpreter.memory.read(201), 42)
        self.assertEqual(interpreter.memory.read(202), 42)

    def test_cli_runs_binary_and_writes_csv_dump(self) -> None:
        """Interpreter CLI executes binary program and saves CSV dump."""
        program = [
            Instruction(opcode=OP_LOAD_CONST, field_b=200, field_c=42),
            Instruction(opcode=OP_READ_MEM, field_b=201, field_c=200),
            Instruction(opcode=OP_WRITE_MEM, field_b=201, field_c=202),
        ]
        with tempfile.TemporaryDirectory() as tmp_dir:
            bin_path = Path(tmp_dir) / "prog.bin"
            csv_path = Path(tmp_dir) / "dump.csv"
            bin_path.write_bytes(encode_program(program))
            code = main([str(bin_path), str(csv_path), "200:202"])
            self.assertEqual(code, EXIT_SUCCESS)
            with csv_path.open("r", encoding="utf-8", newline="") as handle:
                rows = list(csv.reader(handle))
            self.assertEqual(rows, EXPECTED_CSV_ROWS)

    def test_parse_address_range_variants_and_errors(self) -> None:
        """Range parser accepts colon/dash separators and rejects invalid."""
        self.assertEqual(parse_address_range("10:20"), (10, 20))
        self.assertEqual(parse_address_range("10-20"), (10, 20))
        with self.assertRaises(ValueError):
            parse_address_range("bad_range")
        with self.assertRaises(ValueError):
            parse_address_range("20:10")

    def test_min_op_raises_not_implemented_on_stage5(self) -> None:
        """ALU min() is deferred until Stage 7."""
        program = [
            Instruction(opcode=OP_MIN, field_b=100, field_c=101, field_d=102)
        ]
        interpreter = Interpreter()
        with self.assertRaises(NotImplementedError):
            interpreter.run(encode_program(program))


if __name__ == "__main__":
    unittest.main()
