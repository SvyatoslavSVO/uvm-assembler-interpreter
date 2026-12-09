"""Unit and end-to-end tests for Stage 7: ALU min() instruction."""

import contextlib
import csv
import io
import tempfile
import unittest
from pathlib import Path

from src.assembler import EXIT_SUCCESS as ASM_OK
from src.assembler import main as asm_main
from src.interpreter import EXIT_SUCCESS as VM_OK
from src.interpreter import Interpreter
from src.interpreter import main as vm_main
from src.isa import Instruction, OP_MIN

MIN_PROGRAM_PATH = Path(__file__).parent / "programs" / "test_min.asm"
RESULT_START = 530
EXPECTED_RESULTS = [15, 23, 50, 0]
DUMP_RANGE = "530:533"


class TestStage7AluMin(unittest.TestCase):
    """Tests for ALU binary min() with indirect addressing."""

    def test_min_program_end_to_end_csv_dump(self) -> None:
        """Assembled test_min.asm computes expected minima into memory."""
        with tempfile.TemporaryDirectory() as tmp_dir:
            bin_path = Path(tmp_dir) / "test_min.bin"
            csv_path = Path(tmp_dir) / "test_min_dump.csv"
            with contextlib.redirect_stdout(io.StringIO()):
                asm_code = asm_main([str(MIN_PROGRAM_PATH), str(bin_path)])
            self.assertEqual(asm_code, ASM_OK)

            vm_code = vm_main([str(bin_path), str(csv_path), DUMP_RANGE])
            self.assertEqual(vm_code, VM_OK)

            with csv_path.open("r", encoding="utf-8", newline="") as handle:
                rows = list(csv.DictReader(handle))

            actual = [int(row["value"]) for row in rows]
            self.assertEqual(actual, EXPECTED_RESULTS)

    def test_execute_min_directly_uses_indirect_b_address(self) -> None:
        """min() reads first operand from D and second from MEM[MEM[B]]."""
        interpreter = Interpreter()
        interpreter.memory.write(600, 75)
        interpreter.memory.write(610, 620)
        interpreter.memory.write(620, 19)
        instruction = Instruction(
            opcode=OP_MIN, field_b=610, field_c=630, field_d=600
        )
        interpreter.execute(instruction)
        self.assertEqual(interpreter.memory.read(630), 19)

    def test_execute_min_without_field_d_raises_value_error(self) -> None:
        """Executing min() without field D raises ValueError."""
        interpreter = Interpreter()
        bad_instruction = Instruction(opcode=OP_MIN, field_b=10, field_c=20)
        with self.assertRaises(ValueError):
            interpreter.execute(bad_instruction)


if __name__ == "__main__":
    unittest.main()
