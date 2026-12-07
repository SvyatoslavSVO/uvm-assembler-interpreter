"""Parser translating algebraic UVM assembly into IR instructions."""

import re

from src.isa import (
    Instruction,
    MAX_ADDR_VALUE,
    MAX_CONST_VALUE,
    OP_LOAD_CONST,
    OP_MIN,
    OP_READ_MEM,
    OP_WRITE_MEM,
    validate_field,
)

COMMENT_MARKER = "#"
MAX_COMMENT_SPLIT = 1
BEFORE_COMMENT_INDEX = 0
FIRST_LINE_NUMBER = 1

LOAD_CONST_PATTERN = re.compile(
    r"^mem\[(?P<addr_b>\d+)\]\s*=\s*(?P<const_c>\d+)$"
)
READ_MEM_PATTERN = re.compile(
    r"^mem\[(?P<addr_b>\d+)\]\s*=\s*mem\[(?P<addr_c>\d+)\]$"
)
WRITE_MEM_PATTERN = re.compile(
    r"^mem\[(?P<addr_b>\d+)\]\s*->\s*mem\[(?P<addr_c>\d+)\]$"
)
MIN_OP_PATTERN = re.compile(
    r"^mem\[(?P<addr_c>\d+)\]\s*=\s*min\(\s*"
    r"mem\[(?P<addr_d>\d+)\]\s*,\s*"
    r"mem\[mem\[(?P<addr_b>\d+)\]\]\s*\)$"
)


def strip_comment(line: str) -> str:
    """Remove trailing assembly comments and surrounding whitespace."""
    return line.split(
        COMMENT_MARKER, maxsplit=MAX_COMMENT_SPLIT
    )[BEFORE_COMMENT_INDEX].strip()


def _parse_load_const(match: re.Match[str]) -> Instruction:
    """Build a load-constant instruction from a regex match."""
    addr_b = validate_field(
        int(match.group("addr_b")), MAX_ADDR_VALUE, "B"
    )
    const_c = validate_field(
        int(match.group("const_c")), MAX_CONST_VALUE, "C"
    )
    return Instruction(
        opcode=OP_LOAD_CONST, field_b=addr_b, field_c=const_c
    )


def _parse_read_mem(match: re.Match[str]) -> Instruction:
    """Build a memory-read instruction from a regex match."""
    addr_b = validate_field(
        int(match.group("addr_b")), MAX_ADDR_VALUE, "B"
    )
    addr_c = validate_field(
        int(match.group("addr_c")), MAX_ADDR_VALUE, "C"
    )
    return Instruction(
        opcode=OP_READ_MEM, field_b=addr_b, field_c=addr_c
    )


def _parse_write_mem(match: re.Match[str]) -> Instruction:
    """Build a memory-write instruction from a regex match."""
    addr_b = validate_field(
        int(match.group("addr_b")), MAX_ADDR_VALUE, "B"
    )
    addr_c = validate_field(
        int(match.group("addr_c")), MAX_ADDR_VALUE, "C"
    )
    return Instruction(
        opcode=OP_WRITE_MEM, field_b=addr_b, field_c=addr_c
    )


def _parse_min_op(match: re.Match[str]) -> Instruction:
    """Build a binary min() instruction from a regex match."""
    addr_b = validate_field(
        int(match.group("addr_b")), MAX_ADDR_VALUE, "B"
    )
    addr_c = validate_field(
        int(match.group("addr_c")), MAX_ADDR_VALUE, "C"
    )
    addr_d = validate_field(
        int(match.group("addr_d")), MAX_ADDR_VALUE, "D"
    )
    return Instruction(
        opcode=OP_MIN, field_b=addr_b, field_c=addr_c, field_d=addr_d
    )


INSTRUCTION_RULES = (
    (LOAD_CONST_PATTERN, _parse_load_const),
    (READ_MEM_PATTERN, _parse_read_mem),
    (WRITE_MEM_PATTERN, _parse_write_mem),
    (MIN_OP_PATTERN, _parse_min_op),
)


def parse_line(line: str, line_number: int) -> Instruction | None:
    """Parse a single line of assembly code into an Instruction or None."""
    cleaned = strip_comment(line)
    if not cleaned:
        return None
    for pattern, builder in INSTRUCTION_RULES:
        match = pattern.match(cleaned)
        if match is not None:
            return builder(match)
    raise ValueError(
        f"Syntax error at line {line_number}: {cleaned!r}"
    )


def parse_program(source_text: str) -> list[Instruction]:
    """Translate full assembly source text into a list of IR instructions."""
    instructions: list[Instruction] = []
    for line_number, line in enumerate(
        source_text.splitlines(), start=FIRST_LINE_NUMBER
    ):
        instruction = parse_line(line, line_number)
        if instruction is not None:
            instructions.append(instruction)
    return instructions
