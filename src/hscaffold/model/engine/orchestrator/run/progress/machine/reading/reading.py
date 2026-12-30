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
    SEMachineReadingInvalidTempFreeBytes,
    SEMachineReadingInvalidTempFreeInodes,
    SEMachineReadingInvalidTempTotalBytes,
    SEMachineReadingInvalidTempTotalInodes,
    SEMachineReadingMemoryUsedAboveTotal,
    SEMachineReadingTempFreeBytesAboveTotal,
    SEMachineReadingTempFreeInodesAboveTotal,
)


class MachineReading(BaseModel):
    """The CPU, memory and temporary volume at one moment, each figure ``None`` when it could not be read.

    Attributes:
        CPU_PERCENT_MIN (ClassVar[float]): The smallest CPU use, in percent.
        CPU_PERCENT_MAX (ClassVar[float]): The largest CPU use, in percent.
        TEMP_FREE_INODES_PERCENT_MIN (ClassVar[float]): The share of free inodes, in percent, below which the volume
            of the run's temporary folder is nearly full.
        TEMP_FREE_BYTES_PERCENT_MIN (ClassVar[float]): The share of free bytes, in percent, below which the volume of
            the run's temporary folder is nearly full.
        cpu_percent (Optional[float]): The CPU in use, in percent.
        memory_used_bytes (Optional[int]): The memory in use, in bytes.
        memory_total_bytes (Optional[int]): The memory of the machine, in bytes.
        temp_free_inodes (Optional[int]): The free inodes of the volume of the run's temporary folder.
        temp_total_inodes (Optional[int]): The inodes of that volume.
        temp_free_bytes (Optional[int]): The bytes free on that volume for an unprivileged user.
        temp_total_bytes (Optional[int]): The bytes of that volume.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    CPU_PERCENT_MIN: ClassVar[float] = 0.0
    CPU_PERCENT_MAX: ClassVar[float] = 100.0
    TEMP_FREE_INODES_PERCENT_MIN: ClassVar[float] = 10.0
    TEMP_FREE_BYTES_PERCENT_MIN: ClassVar[float] = 10.0

    cpu_percent: Optional[float] = Field(default=None, description="The CPU in use, in percent.")
    memory_used_bytes: Optional[int] = Field(default=None, description="The memory in use, in bytes.")
    memory_total_bytes: Optional[int] = Field(default=None, description="The memory of the machine, in bytes.")
    temp_free_inodes: Optional[int] = Field(default=None, description="The free inodes of the temporary volume.")
    temp_total_inodes: Optional[int] = Field(default=None, description="The inodes of the temporary volume.")
    temp_free_bytes: Optional[int] = Field(default=None, description="The free bytes of the temporary volume.")
    temp_total_bytes: Optional[int] = Field(default=None, description="The bytes of the temporary volume.")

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

    @field_validator("temp_free_inodes", mode="before")
    def validate_temp_free_inodes(cls, value: Optional[JsonValue]) -> Optional[int]:
        """Check that the count of free inodes is ``None`` or an integer of at least zero.

        Args:
            value (Optional[JsonValue]): The raw count of free inodes.

        Returns:
            Optional[int]: The count of free inodes.

        Raises:
            SEMachineReadingInvalidTempFreeInodes: If the value is neither.
        """
        if value is None:
            return None
        if isinstance(value, bool) or not isinstance(value, int) or value < 0:
            raise SEMachineReadingInvalidTempFreeInodes(
                f"Invalid temp_free_inodes: {value!r}.",
                "Must be None or an integer of at least 0.",
            )
        return value

    @field_validator("temp_total_inodes", mode="before")
    def validate_temp_total_inodes(cls, value: Optional[JsonValue]) -> Optional[int]:
        """Check that the count of inodes is ``None`` or an integer above zero.

        Args:
            value (Optional[JsonValue]): The raw count of inodes.

        Returns:
            Optional[int]: The count of inodes.

        Raises:
            SEMachineReadingInvalidTempTotalInodes: If the value is neither.
        """
        if value is None:
            return None
        if isinstance(value, bool) or not isinstance(value, int) or value <= 0:
            raise SEMachineReadingInvalidTempTotalInodes(
                f"Invalid temp_total_inodes: {value!r}.",
                "Must be None or an integer above 0.",
            )
        return value

    @field_validator("temp_free_bytes", mode="before")
    def validate_temp_free_bytes(cls, value: Optional[JsonValue]) -> Optional[int]:
        """Check that the count of free bytes is ``None`` or an integer of at least zero.

        Args:
            value (Optional[JsonValue]): The raw count of free bytes.

        Returns:
            Optional[int]: The count of free bytes.

        Raises:
            SEMachineReadingInvalidTempFreeBytes: If the value is neither.
        """
        if value is None:
            return None
        if isinstance(value, bool) or not isinstance(value, int) or value < 0:
            raise SEMachineReadingInvalidTempFreeBytes(
                f"Invalid temp_free_bytes: {value!r}.",
                "Must be None or an integer of at least 0.",
            )
        return value

    @field_validator("temp_total_bytes", mode="before")
    def validate_temp_total_bytes(cls, value: Optional[JsonValue]) -> Optional[int]:
        """Check that the count of bytes is ``None`` or an integer above zero.

        Args:
            value (Optional[JsonValue]): The raw count of bytes.

        Returns:
            Optional[int]: The count of bytes.

        Raises:
            SEMachineReadingInvalidTempTotalBytes: If the value is neither.
        """
        if value is None:
            return None
        if isinstance(value, bool) or not isinstance(value, int) or value <= 0:
            raise SEMachineReadingInvalidTempTotalBytes(
                f"Invalid temp_total_bytes: {value!r}.",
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

    @model_validator(mode="after")
    def validate_temp_volume(self) -> MachineReading:  # noqa: N804
        """Check that no free figure of the temporary volume is above its total.

        Returns:
            MachineReading: The reading.

        Raises:
            SEMachineReadingTempFreeInodesAboveTotal: If the free inodes are above the total.
            SEMachineReadingTempFreeBytesAboveTotal: If the free bytes are above the total.
        """
        if (
            self.temp_free_inodes is not None
            and self.temp_total_inodes is not None
            and self.temp_free_inodes > self.temp_total_inodes
        ):
            raise SEMachineReadingTempFreeInodesAboveTotal(
                f"Invalid temp_free_inodes: {self.temp_free_inodes!r}.",
                f"Must not be above temp_total_inodes: {self.temp_total_inodes!r}.",
            )
        if (
            self.temp_free_bytes is not None
            and self.temp_total_bytes is not None
            and self.temp_free_bytes > self.temp_total_bytes
        ):
            raise SEMachineReadingTempFreeBytesAboveTotal(
                f"Invalid temp_free_bytes: {self.temp_free_bytes!r}.",
                f"Must not be above temp_total_bytes: {self.temp_total_bytes!r}.",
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

    def temp_free_inodes_percent(self) -> Optional[float]:
        """Give the free inodes of the temporary volume as a percentage of its total.

        Returns:
            Optional[float]: The percentage, ``None`` when either figure is not known.
        """
        if self.temp_free_inodes is None or self.temp_total_inodes is None:
            return None
        return self.temp_free_inodes * 100 / self.temp_total_inodes

    def temp_free_bytes_percent(self) -> Optional[float]:
        """Give the free bytes of the temporary volume as a percentage of its total.

        Returns:
            Optional[float]: The percentage, ``None`` when either figure is not known.
        """
        if self.temp_free_bytes is None or self.temp_total_bytes is None:
            return None
        return self.temp_free_bytes * 100 / self.temp_total_bytes

    def temp_inodes_low(self) -> bool:
        """Tell whether the temporary volume is nearly out of inodes.

        Returns:
            bool: ``True`` when the share of free inodes is known and below ``TEMP_FREE_INODES_PERCENT_MIN``.
        """
        percent = self.temp_free_inodes_percent()
        return percent is not None and percent < self.TEMP_FREE_INODES_PERCENT_MIN

    def temp_bytes_low(self) -> bool:
        """Tell whether the temporary volume is nearly out of room.

        Returns:
            bool: ``True`` when the share of free bytes is known and below ``TEMP_FREE_BYTES_PERCENT_MIN``.
        """
        percent = self.temp_free_bytes_percent()
        return percent is not None and percent < self.TEMP_FREE_BYTES_PERCENT_MIN
