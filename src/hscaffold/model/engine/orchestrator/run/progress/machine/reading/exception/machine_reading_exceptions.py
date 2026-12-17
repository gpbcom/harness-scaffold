from __future__ import annotations

from hscaffold.core.exception import SEInvalidModelException


class SEInvalidMachineReadingException(SEInvalidModelException):
    """Exception raised when an invalid MachineReading is provided."""


class SEMachineReadingInvalidCpuPercent(SEInvalidMachineReadingException):
    """Exception raised when an invalid ``cpu_percent`` is provided."""


class SEMachineReadingInvalidMemoryTotalBytes(SEInvalidMachineReadingException):
    """Exception raised when an invalid ``memory_total_bytes`` is provided."""


class SEMachineReadingInvalidMemoryUsedBytes(SEInvalidMachineReadingException):
    """Exception raised when an invalid ``memory_used_bytes`` is provided."""


class SEMachineReadingMemoryUsedAboveTotal(SEInvalidMachineReadingException):
    """Exception raised when the memory used is above the memory total."""
