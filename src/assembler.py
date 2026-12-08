"""Command-line interface for the UVM assembler (Variant 15)."""

import argparse
from pathlib import Path

from src.encoder import encode_instruction, encode_program, format_bytes
from src.isa import Instruction
from src.parser import parse_program

EXIT_SUCCESS = 0


def build_arg_parser() -> argparse.ArgumentParser:
    """Create the CLI argument parser for the UVM assembler."""
    parser = argparse.ArgumentParser(
        description="Assembler for the UVM (Variant 15)."
    )
    parser.add_argument(
        "source",
        type=Path,
        help="Path to the assembly source file.",
    )
    parser.add_argument(
        "output",
        type=Path,
        help="Path to the output binary file.",
    )
    parser.add_argument(
        "-t",
        "--test",
        action="store_true",
        help="Enable test mode to print encoded command bytes.",
    )
    return parser


def assemble_to_ir(source_path: Path) -> list[Instruction]:
    """Read an assembly file and translate it into IR instructions."""
    source_text = source_path.read_text(encoding="utf-8")
    return parse_program(source_text)


def assemble_file(
    source_path: Path, output_path: Path
) -> tuple[list[Instruction], bytes]:
    """Assemble a source file and write 11-byte commands to output_path."""
    instructions = assemble_to_ir(source_path)
    machine_code = encode_program(instructions)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_bytes(machine_code)
    return instructions, machine_code


def format_ir_report(instructions: list[Instruction]) -> str:
    """Format a sequence of IR instructions as field-value lines."""
    return "\n".join(
        instruction.format_fields() for instruction in instructions
    )


def format_binary_report(instructions: list[Instruction]) -> str:
    """Format encoded instructions as hex byte lines matching UVM specs."""
    return "\n".join(
        format_bytes(encode_instruction(instruction))
        for instruction in instructions
    )


def main(argv: list[str] | None = None) -> int:
    """Run the UVM assembler CLI."""
    args = build_arg_parser().parse_args(argv)
    instructions, _ = assemble_file(args.source, args.output)
    print(f"Assembled commands: {len(instructions)}")
    if args.test:
        report = format_binary_report(instructions)
        if report:
            print(report)
    return EXIT_SUCCESS


if __name__ == "__main__":
    raise SystemExit(main())
