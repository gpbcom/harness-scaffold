from __future__ import annotations

# Standard library imports
from typing import ClassVar, Optional

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator, model_validator

# First-party imports
from hscaffold.model.engine.orchestrator.run.progress.machine.reading.exception import (
    SEMachineReadingInvalidCpuPercent,
    SEMachineReadingInvalidMemoryTotalBytes,
    SEMachineReadingInvalidMemoryUsedBytes,
    SEMachineReadingMemoryUsedAboveTotal,
)


class MachineReading(BaseModel):
    """The CPU and memory of the machine at one moment, each figure ``None`` when it could not be read.

    Attributes:
        CPU_PERCENT_MIN (ClassVar[float]): The smallest CPU use, in percent.
        CPU_PERCENT_MAX (ClassVar[float]): The largest CPU use, in percent.
        cpu_percent (Optional[float]): The CPU in use, in percent.
        memory_used_bytes (Optional[int]): The memory in use, in bytes.
        memory_total_bytes (Optional[int]): The memory of the machine, in bytes.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    CPU_PERCENT_MIN: ClassVar[float] = 0.0
    CPU_PERCENT_MAX: ClassVar[float] = 100.0

    cpu_percent: Optional[float] = Field(default=None, description="The CPU in use, in percent.")
    memory_used_bytes: Optional[int] = Field(default=None, description="The memory in use, in bytes.")
    memory_total_bytes: Optional[int] = Field(default=None, description="The memory of the machine, in bytes.")

    @field_validator("cpu_percent", mode="before")
    def validate_cpu_percent(cls, value: Optional[JsonValue]) -> Optional[float]:
        """Check that the CPU use is ``None`` or a number in its bounds.

        Args:
            value (Optional[JsonValue]): The raw CPU use.

        Returns:
            Optional[float]: The CPU use, in percent.

        Raises:
            SEMachineReadingInvalidCpuPercent: If the value is neither.
        """
        if value is None:
            return None
        if (
            isinstance(value, bool)
            or not isinstance(value, (int, float))
            or not cls.CPU_PERCENT_MIN <= value <= cls.CPU_PERCENT_MAX
        ):
            raise SEMachineReadingInvalidCpuPercent(
                f"Invalid cpu_percent: {value!r}.",
                f"Must be None or a number in [{cls.CPU_PERCENT_MIN}, {cls.CPU_PERCENT_MAX}].",
            )
        return float(value)

    @field_validator("memory_used_bytes", mode="before")
    def validate_memory_used_bytes(cls, value: Optional[JsonValue]) -> Optional[int]:
        """Check that the memory in use is ``None`` or an integer of at least zero.

        Args:
            value (Optional[JsonValue]): The raw memory in use.

        Returns:
            Optional[int]: The memory in use, in bytes.

        Raises:
            SEMachineReadingInvalidMemoryUsedBytes: If the value is neither.
        """
        if value is None:
            return None
        if isinstance(value, bool) or not isinstance(value, int) or value < 0:
            raise SEMachineReadingInvalidMemoryUsedBytes(
                f"Invalid memory_used_bytes: {value!r}.",
                "Must be None or an integer of at least 0.",
            )
        return value

    @field_validator("memory_total_bytes", mode="before")
    def validate_memory_total_bytes(cls, value: Optional[JsonValue]) -> Optional[int]:
        """Check that the memory total is ``None`` or an integer above zero.

        Args:
            value (Optional[JsonValue]): The raw memory total.

        Returns:
            Optional[int]: The memory total, in bytes.

        Raises:
            SEMachineReadingInvalidMemoryTotalBytes: If the value is neither.
        """
        if value is None:
            return None
        if isinstance(value, bool) or not isinstance(value, int) or value <= 0:
            raise SEMachineReadingInvalidMemoryTotalBytes(
                f"Invalid memory_total_bytes: {value!r}.",
                "Must be None or an integer above 0.",
            )
        return value

    @model_validator(mode="after")
    def validate_memory(self) -> MachineReading:  # noqa: N804
        """Check that the memory in use is not above the memory total.

        Returns:
            MachineReading: The reading.

        Raises:
            SEMachineReadingMemoryUsedAboveTotal: If the memory in use is above the total.
        """
        if (
            self.memory_used_bytes is not None
            and self.memory_total_bytes is not None
            and self.memory_used_bytes > self.memory_total_bytes
        ):
            raise SEMachineReadingMemoryUsedAboveTotal(
                f"Invalid memory_used_bytes: {self.memory_used_bytes!r}.",
                f"Must not be above memory_total_bytes: {self.memory_total_bytes!r}.",
            )
        return self

    ############################
    # Publicly Exposed Methods #
    ############################

    def memory_percent(self) -> Optional[float]:
        """Give the memory in use as a percentage of the total.

        Returns:
            Optional[float]: The percentage, ``None`` when either figure is not known.
        """
        if self.memory_used_bytes is None or self.memory_total_bytes is None:
            return None
        return self.memory_used_bytes * 100 / self.memory_total_bytes
