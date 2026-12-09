"""End-to-end tests for Stage 9: three diverse UVM example programs."""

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

PROGRAMS_DIR = Path(__file__).parent / "programs"
EXAMPLE1_PATH = PROGRAMS_DIR / "example1_clamp_upper.asm"
EXAMPLE2_PATH = PROGRAMS_DIR / "example2_min_of_four.asm"
EXAMPLE3_PATH = PROGRAMS_DIR / "example3_swap_and_min.asm"

EXPECTED_CLAMP = {610: 100, 611: 45, 612: 100, 613: 80}
EXPECTED_TOURNAMENT = {720: 77, 721: 19, 722: 19, 730: 19}
EXPECTED_SWAP_MIN = {800: 250000, 801: 1000000, 830: 250000, 831: 0}


def _run_program_dump(source_path: Path, dump_range: str) -> dict[int, int]:
    """Assemble and execute a program, returning its CSV dump as a dict."""
    with tempfile.TemporaryDirectory() as tmp_dir:
        bin_path = Path(tmp_dir) / "program.bin"
        csv_path = Path(tmp_dir) / "dump.csv"
        with contextlib.redirect_stdout(io.StringIO()):
            asm_code = asm_main([str(source_path), str(bin_path)])
        if asm_code != ASM_OK:
            raise AssertionError(f"Assembler failed with code {asm_code}")
        vm_code = vm_main([str(bin_path), str(csv_path), dump_range])
        if vm_code != VM_OK:
            raise AssertionError(f"Interpreter failed with code {vm_code}")
        with csv_path.open("r", encoding="utf-8", newline="") as handle:
            return {
                int(row["address"]): int(row["value"])
                for row in csv.DictReader(handle)
            }


class TestStage9Examples(unittest.TestCase):
    """Verify CSV memory dumps for all three diverse example programs."""

    def test_example1_clamp_upper(self) -> None:
        """Example 1 clamps values [120, 45, 300, 80] to upper bound 100."""
        dump = _run_program_dump(EXAMPLE1_PATH, "610:613")
        self.assertEqual(dump, EXPECTED_CLAMP)

    def test_example2_min_of_four(self) -> None:
        """Example 2 computes pairwise minima and global min 19."""
        dump = _run_program_dump(EXAMPLE2_PATH, "720:730")
        for addr, expected_val in EXPECTED_TOURNAMENT.items():
            self.assertEqual(dump[addr], expected_val)

    def test_example3_swap_and_min(self) -> None:
        """Example 3 swaps 24-bit values and computes expected minima."""
        dump = _run_program_dump(EXAMPLE3_PATH, "800:831")
        for addr, expected_val in EXPECTED_SWAP_MIN.items():
            self.assertEqual(dump[addr], expected_val)


if __name__ == "__main__":
    unittest.main()
