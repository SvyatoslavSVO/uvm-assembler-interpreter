"""Unit tests for Stage 4: unified UVM memory and binary decoder."""

import unittest

from src.decoder import decode_instruction
from src.encoder import encode_instruction
from src.isa import (
    COMMAND_SIZE_BYTES,
    Instruction,
    OP_LOAD_CONST,
    OP_MIN,
    OP_READ_MEM,
    OP_WRITE_MEM,
)
from src.memory import PROGRAM_START_ADDRESS, UnifiedMemory

SMALL_MEMORY_SIZE = 64
INVALID_ZERO_SIZE = 0
SHORT_COMMAND_BYTES = b"\x2F\x01\x01"
UNKNOWN_OPCODE_BYTES = bytes([99] + [0] * (COMMAND_SIZE_BYTES - 1))

SPEC_PAIRS = [
    (
        Instruction(opcode=OP_LOAD_CONST, field_b=257, field_c=56),
        bytes(
            [0x2F, 0x01, 0x01, 0x00, 0x70, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00]
        ),
    ),
    (
        Instruction(opcode=OP_READ_MEM, field_b=438, field_c=372),
        bytes(
            [0xEC, 0xB6, 0x01, 0x00, 0xE8, 0x02, 0x00, 0x00, 0x00, 0x00, 0x00]
        ),
    ),
    (
        Instruction(opcode=OP_WRITE_MEM, field_b=176, field_c=348),
        bytes(
            [0xE1, 0xB0, 0x00, 0x00, 0xB8, 0x02, 0x00, 0x00, 0x00, 0x00, 0x00]
        ),
    ),
    (
        Instruction(opcode=OP_MIN, field_b=411, field_c=250, field_d=205),
        bytes(
            [0xC6, 0x9B, 0x01, 0x00, 0xF4, 0x01, 0x00, 0x34, 0x03, 0x00, 0x00]
        ),
    ),
]


class TestStage4Decoder(unittest.TestCase):
    """Tests for decoding 11-byte commands into IR."""

    def test_decode_all_spec_instructions(self) -> None:
        """All 4 specification byte sequences decode to exact IR."""
        for expected_ir, raw_bytes in SPEC_PAIRS:
            self.assertEqual(decode_instruction(raw_bytes), expected_ir)
            self.assertEqual(
                decode_instruction(encode_instruction(expected_ir)),
                expected_ir,
            )

    def test_decode_wrong_length_raises_value_error(self) -> None:
        """Byte chunks shorter than 11 bytes raise ValueError."""
        with self.assertRaises(ValueError):
            decode_instruction(SHORT_COMMAND_BYTES)

    def test_decode_unknown_opcode_raises_value_error(self) -> None:
        """Unknown opcodes in binary stream raise ValueError."""
        with self.assertRaises(ValueError):
            decode_instruction(UNKNOWN_OPCODE_BYTES)


class TestStage4UnifiedMemory(unittest.TestCase):
    """Tests for the unified instruction and data memory model."""

    def test_load_program_and_fetch_command(self) -> None:
        """Program bytes reside in unified memory and fetch accurately."""
        memory = UnifiedMemory(size=SMALL_MEMORY_SIZE)
        code = SPEC_PAIRS[0][1] + SPEC_PAIRS[1][1]
        loaded_len = memory.load_program(code)
        self.assertEqual(loaded_len, len(code))
        self.assertEqual(
            memory.fetch_command(PROGRAM_START_ADDRESS), SPEC_PAIRS[0][1]
        )
        self.assertEqual(
            memory.fetch_command(COMMAND_SIZE_BYTES), SPEC_PAIRS[1][1]
        )
        self.assertEqual(memory.read(PROGRAM_START_ADDRESS), OP_LOAD_CONST)

    def test_read_write_and_slice_range(self) -> None:
        """Data cells in the same memory space can be written and dumped."""
        memory = UnifiedMemory(size=SMALL_MEMORY_SIZE)
        memory.write(40, 123)
        memory.write(41, 456)
        self.assertEqual(memory.read(40), 123)
        self.assertEqual(
            memory.slice_range(40, 42), [(40, 123), (41, 456), (42, 0)]
        )

    def test_invalid_memory_operations_raise_errors(self) -> None:
        """Out-of-bounds access, bad size, and bad program length fail."""
        with self.assertRaises(ValueError):
            UnifiedMemory(size=INVALID_ZERO_SIZE)
        memory = UnifiedMemory(size=SMALL_MEMORY_SIZE)
        with self.assertRaises(ValueError):
            memory.load_program(SHORT_COMMAND_BYTES)
        with self.assertRaises(IndexError):
            memory.read(SMALL_MEMORY_SIZE)
        with self.assertRaises(ValueError):
            memory.slice_range(10, 5)


if __name__ == "__main__":
    unittest.main()
