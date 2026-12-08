"""Unified instruction and data memory model for UVM Variant 15."""

from src.isa import COMMAND_SIZE_BYTES

DEFAULT_MEMORY_SIZE = 65536
INITIAL_CELL_VALUE = 0
PROGRAM_START_ADDRESS = 0
MIN_MEMORY_SIZE = 1
ZERO_REMAINDER = 0
INCLUSIVE_STEP = 1


class UnifiedMemory:
    """Linear memory array shared by UVM instructions and data."""

    def __init__(self, size: int = DEFAULT_MEMORY_SIZE) -> None:
        """Initialize unified memory filled with zeros."""
        if size < MIN_MEMORY_SIZE:
            raise ValueError(f"Memory size must be positive, got {size}")
        self._cells: list[int] = [INITIAL_CELL_VALUE] * size

    @property
    def size(self) -> int:
        """Return total number of addressable memory cells."""
        return len(self._cells)

    def _check_address(self, address: int) -> None:
        """Validate that a single address lies within memory bounds."""
        if address < PROGRAM_START_ADDRESS or address >= self.size:
            raise IndexError(
                f"Memory address {address} out of bounds "
                f"[{PROGRAM_START_ADDRESS}, {self.size - INCLUSIVE_STEP}]"
            )

    def load_program(self, code: bytes) -> int:
        """Load raw program bytes starting at address 0 and return length."""
        code_length = len(code)
        if code_length % COMMAND_SIZE_BYTES != ZERO_REMAINDER:
            raise ValueError(
                f"Program size {code_length} is not a multiple of "
                f"{COMMAND_SIZE_BYTES} bytes"
            )
        if code_length > self.size:
            raise ValueError(
                f"Program size {code_length} exceeds memory size {self.size}"
            )
        for offset, byte_value in enumerate(code):
            self._cells[PROGRAM_START_ADDRESS + offset] = byte_value
        return code_length

    def fetch_command(self, address: int) -> bytes:
        """Fetch an 11-byte raw instruction starting at the given address."""
        end_address = address + COMMAND_SIZE_BYTES
        if address < PROGRAM_START_ADDRESS or end_address > self.size:
            raise IndexError(
                f"Command at address {address} exceeds memory bounds"
            )
        return bytes(self._cells[address:end_address])

    def read(self, address: int) -> int:
        """Read an integer value from unified memory."""
        self._check_address(address)
        return self._cells[address]

    def write(self, address: int, value: int) -> None:
        """Write an integer value to unified memory."""
        self._check_address(address)
        self._cells[address] = value

    def slice_range(self, start: int, end: int) -> list[tuple[int, int]]:
        """Return (address, value) pairs for inclusive range [start, end]."""
        if start > end:
            raise ValueError(f"Invalid dump range: {start} > {end}")
        self._check_address(start)
        self._check_address(end)
        return [
            (addr, self._cells[addr])
            for addr in range(start, end + INCLUSIVE_STEP)
        ]
