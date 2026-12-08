"""Unit tests for Stage 3: assembler CLI binary output and test mode."""

import contextlib
import io
import tempfile
import unittest
from pathlib import Path

from src.assembler import EXIT_SUCCESS, main
from src.isa import COMMAND_SIZE_BYTES

SPEC_PROGRAM_PATH = Path(__file__).parent / "programs" / "spec_tests.asm"
SPEC_COMMAND_COUNT = 4

EXPECTED_BINARY = bytes(
    [
        0x2F, 0x01, 0x01, 0x00, 0x70, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00,
        0xEC, 0xB6, 0x01, 0x00, 0xE8, 0x02, 0x00, 0x00, 0x00, 0x00, 0x00,
        0xE1, 0xB0, 0x00, 0x00, 0xB8, 0x02, 0x00, 0x00, 0x00, 0x00, 0x00,
        0xC6, 0x9B, 0x01, 0x00, 0xF4, 0x01, 0x00, 0x34, 0x03, 0x00, 0x00,
    ]
)

EXPECTED_TEST_OUTPUT = "\n".join(
    [
        f"Assembled commands: {SPEC_COMMAND_COUNT}",
        "0x2F, 0x01, 0x01, 0x00, 0x70, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00",
        "0xEC, 0xB6, 0x01, 0x00, 0xE8, 0x02, 0x00, 0x00, 0x00, 0x00, 0x00",
        "0xE1, 0xB0, 0x00, 0x00, 0xB8, 0x02, 0x00, 0x00, 0x00, 0x00, 0x00",
        "0xC6, 0x9B, 0x01, 0x00, 0xF4, 0x01, 0x00, 0x34, 0x03, 0x00, 0x00",
    ]
)


class TestStage3AssemblerCLI(unittest.TestCase):
    """Tests for assembler CLI binary generation and byte test mode."""

    def test_cli_writes_binary_and_prints_count(self) -> None:
        """CLI writes 44-byte binary matching spec and prints command count."""
        with tempfile.TemporaryDirectory() as tmp_dir:
            output_path = Path(tmp_dir) / "spec_tests.bin"
            buffer = io.StringIO()
            with contextlib.redirect_stdout(buffer):
                code = main([str(SPEC_PROGRAM_PATH), str(output_path)])
            self.assertEqual(code, EXIT_SUCCESS)
            self.assertTrue(output_path.exists())
            raw = output_path.read_bytes()
            self.assertEqual(len(raw), SPEC_COMMAND_COUNT * COMMAND_SIZE_BYTES)
            self.assertEqual(raw, EXPECTED_BINARY)
            self.assertEqual(
                buffer.getvalue().strip(),
                f"Assembled commands: {SPEC_COMMAND_COUNT}",
            )

    def test_cli_test_mode_prints_spec_bytes(self) -> None:
        """CLI --test prints command count and hex byte lines."""
        with tempfile.TemporaryDirectory() as tmp_dir:
            output_path = Path(tmp_dir) / "spec_tests.bin"
            buffer = io.StringIO()
            with contextlib.redirect_stdout(buffer):
                code = main(
                    [str(SPEC_PROGRAM_PATH), str(output_path), "--test"]
                )
            self.assertEqual(code, EXIT_SUCCESS)
            self.assertEqual(buffer.getvalue().strip(), EXPECTED_TEST_OUTPUT)


if __name__ == "__main__":
    unittest.main()
