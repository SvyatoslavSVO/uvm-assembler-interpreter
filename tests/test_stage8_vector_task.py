"""End-to-end tests for Stage 8: main task elementwise min() of 6-vectors."""

import contextlib
import csv
import io
import tempfile
import unittest
from pathlib import Path

from src.assembler import EXIT_SUCCESS as ASM_OK
from src.assembler import main as asm_main
from src.interpreter import EXIT_SUCCESS as VM_OK
from src.interpreter import main as vm_main

VECTOR_TASK_PATH = Path(__file__).parent / "programs" / "vector_min6.asm"
VECTOR1_START = 1000
VECTOR2_START = 1010
VECTOR_LENGTH = 6
DUMP_RANGE = "1000:1015"

VECTOR1_VALUES = [45, 12, 88, 7, 100, 33]
EXPECTED_VECTOR2 = [20, 12, 88, 7, 42, 10]


class TestStage8VectorTask(unittest.TestCase):
    """Integration tests for the Variant 15 vector min() task."""

    def test_vector_min6_writes_result_into_second_vector(self) -> None:
        """Elementwise min() of two 6-vectors overwrites the second vector."""
        with tempfile.TemporaryDirectory() as tmp_dir:
            bin_path = Path(tmp_dir) / "vector_min6.bin"
            csv_path = Path(tmp_dir) / "vector_min6_dump.csv"
            with contextlib.redirect_stdout(io.StringIO()):
                asm_code = asm_main([str(VECTOR_TASK_PATH), str(bin_path)])
            self.assertEqual(asm_code, ASM_OK)

            vm_code = vm_main([str(bin_path), str(csv_path), DUMP_RANGE])
            self.assertEqual(vm_code, VM_OK)

            with csv_path.open("r", encoding="utf-8", newline="") as handle:
                rows = list(csv.DictReader(handle))

            memory_map = {
                int(row["address"]): int(row["value"]) for row in rows
            }
            for offset in range(VECTOR_LENGTH):
                self.assertEqual(
                    memory_map[VECTOR1_START + offset], VECTOR1_VALUES[offset]
                )
                self.assertEqual(
                    memory_map[VECTOR2_START + offset],
                    EXPECTED_VECTOR2[offset],
                )


if __name__ == "__main__":
    unittest.main()
