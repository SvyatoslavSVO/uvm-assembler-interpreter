"""End-to-end tests for Stage 6: copying an array in unified memory."""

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

COPY_PROGRAM_PATH = Path(__file__).parent / "programs" / "copy_array.asm"
SOURCE_VALUES = [10, 25, 300, 4096, 77]
SOURCE_START = 500
DEST_START = 510
DUMP_RANGE = "500:514"
ARRAY_LENGTH = 5


class TestStage6CopyArray(unittest.TestCase):
    """Integration tests assembling and running the array copy program."""

    def test_copy_array_end_to_end_csv_dump(self) -> None:
        """Assembled copy_array.asm copies 5 elements and dumps CSV."""
        with tempfile.TemporaryDirectory() as tmp_dir:
            bin_path = Path(tmp_dir) / "copy_array.bin"
            csv_path = Path(tmp_dir) / "copy_array_dump.csv"
            with contextlib.redirect_stdout(io.StringIO()):
                asm_code = asm_main([str(COPY_PROGRAM_PATH), str(bin_path)])
            self.assertEqual(asm_code, ASM_OK)

            vm_code = vm_main([str(bin_path), str(csv_path), DUMP_RANGE])
            self.assertEqual(vm_code, VM_OK)

            with csv_path.open("r", encoding="utf-8", newline="") as handle:
                rows = list(csv.DictReader(handle))

            memory_map = {
                int(row["address"]): int(row["value"]) for row in rows
            }
            for offset in range(ARRAY_LENGTH):
                expected = SOURCE_VALUES[offset]
                self.assertEqual(memory_map[SOURCE_START + offset], expected)
                self.assertEqual(memory_map[DEST_START + offset], expected)


if __name__ == "__main__":
    unittest.main()
