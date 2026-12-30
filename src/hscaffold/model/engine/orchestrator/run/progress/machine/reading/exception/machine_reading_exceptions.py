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


class SEMachineReadingInvalidTempFreeBytes(SEInvalidMachineReadingException):
    """Exception raised when an invalid ``temp_free_bytes`` is provided."""


class SEMachineReadingInvalidTempFreeInodes(SEInvalidMachineReadingException):
    """Exception raised when an invalid ``temp_free_inodes`` is provided."""


class SEMachineReadingInvalidTempTotalBytes(SEInvalidMachineReadingException):
    """Exception raised when an invalid ``temp_total_bytes`` is provided."""


class SEMachineReadingInvalidTempTotalInodes(SEInvalidMachineReadingException):
    """Exception raised when an invalid ``temp_total_inodes`` is provided."""


class SEMachineReadingMemoryUsedAboveTotal(SEInvalidMachineReadingException):
    """Exception raised when the memory used is above the memory total."""


class SEMachineReadingTempFreeBytesAboveTotal(SEInvalidMachineReadingException):
    """Exception raised when the free bytes of the temporary volume are above its total."""


class SEMachineReadingTempFreeInodesAboveTotal(SEInvalidMachineReadingException):
    """Exception raised when the free inodes of the temporary volume are above its total."""
