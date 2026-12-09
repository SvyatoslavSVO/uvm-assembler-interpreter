"""Core interpreter, CSV memory dumper, and CLI for UVM Variant 15."""

import argparse
import csv
import re
from pathlib import Path

from src.decoder import decode_instruction
from src.isa import (
    COMMAND_SIZE_BYTES,
    Instruction,
    OP_LOAD_CONST,
    OP_MIN,
    OP_READ_MEM,
    OP_WRITE_MEM,
)
from src.memory import (
    DEFAULT_MEMORY_SIZE,
    PROGRAM_START_ADDRESS,
    UnifiedMemory,
)

EXIT_SUCCESS = 0
CSV_HEADER = ("address", "value")
RANGE_PATTERN = re.compile(r"^\s*(?P<start>\d+)\s*[:\-]\s*(?P<end>\d+)\s*$")


class Interpreter:
    """Virtual machine interpreter with unified instruction/data memory."""

    def __init__(self, memory_size: int = DEFAULT_MEMORY_SIZE) -> None:
        """Create an interpreter instance with initialized unified memory."""
        self._memory = UnifiedMemory(size=memory_size)

    @property
    def memory(self) -> UnifiedMemory:
        """Return the unified memory instance of the virtual machine."""
        return self._memory

    def _execute_min(self, instruction: Instruction) -> None:
        """Execute binary min() with indirect addressing via field B."""
        if instruction.field_d is None:
            raise ValueError("Instruction min() requires field D")
        first_operand = self._memory.read(instruction.field_d)
        indirect_address = self._memory.read(instruction.field_b)
        second_operand = self._memory.read(indirect_address)
        result = min(first_operand, second_operand)
        self._memory.write(instruction.field_c, result)

    def execute(self, instruction: Instruction) -> None:
        """Execute a single decoded IR instruction."""
        if instruction.opcode == OP_LOAD_CONST:
            self._memory.write(instruction.field_b, instruction.field_c)
            return
        if instruction.opcode == OP_READ_MEM:
            value = self._memory.read(instruction.field_c)
            self._memory.write(instruction.field_b, value)
            return
        if instruction.opcode == OP_WRITE_MEM:
            value = self._memory.read(instruction.field_b)
            self._memory.write(instruction.field_c, value)
            return
        if instruction.opcode == OP_MIN:
            self._execute_min(instruction)
            return
        raise ValueError(f"Unsupported opcode: {instruction.opcode}")

    def run(self, code: bytes) -> None:
        """Load binary program into unified memory and execute all commands."""
        program_end = self._memory.load_program(code)
        program_counter = PROGRAM_START_ADDRESS
        while program_counter < program_end:
            raw_command = self._memory.fetch_command(program_counter)
            instruction = decode_instruction(raw_command)
            self.execute(instruction)
            program_counter += COMMAND_SIZE_BYTES


def parse_address_range(range_text: str) -> tuple[int, int]:
    """Parse a memory dump range string formatted as start:end or start-end."""
    match = RANGE_PATTERN.match(range_text)
    if match is None:
        raise ValueError(
            f"Invalid address range {range_text!r}; expected start:end"
        )
    start = int(match.group("start"))
    end = int(match.group("end"))
    if start > end:
        raise ValueError(f"Range start {start} exceeds range end {end}")
    return start, end


def save_memory_dump_csv(
    memory: UnifiedMemory, dump_path: Path, start: int, end: int
) -> None:
    """Write memory cells in inclusive range [start, end] to a CSV file."""
    rows = memory.slice_range(start, end)
    dump_path.parent.mkdir(parents=True, exist_ok=True)
    with dump_path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(CSV_HEADER)
        writer.writerows(rows)


def build_arg_parser() -> argparse.ArgumentParser:
    """Create the CLI argument parser for the UVM interpreter."""
    parser = argparse.ArgumentParser(
        description="Interpreter for the UVM (Variant 15)."
    )
    parser.add_argument(
        "binary",
        type=Path,
        help="Path to the assembled binary program.",
    )
    parser.add_argument(
        "dump",
        type=Path,
        help="Path to the output CSV memory dump.",
    )
    parser.add_argument(
        "range",
        type=str,
        help="Inclusive memory address range for dump (start:end).",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    """Run the UVM interpreter CLI."""
    args = build_arg_parser().parse_args(argv)
    start, end = parse_address_range(args.range)
    code = args.binary.read_bytes()
    interpreter = Interpreter()
    interpreter.run(code)
    save_memory_dump_csv(interpreter.memory, args.dump, start, end)
    return EXIT_SUCCESS


if __name__ == "__main__":
    raise SystemExit(main())
