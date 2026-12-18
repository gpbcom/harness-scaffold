from __future__ import annotations

# Standard library imports
from typing import ClassVar, Optional, Tuple

# Third-party imports
from pydantic import Field, JsonValue, field_validator, model_validator

# First-party imports
from hscaffold.model.module.qa.model import QaModel
from hscaffold.model.module.qa.persona.device.exception import (
    SEPersonaDeviceInvalidTerminal,
    SEPersonaDeviceInvalidViewport,
    SEPersonaDeviceNoSize,
)


class PersonaDevice(QaModel):
    """The screen or the terminal a persona works on.

    Attributes:
        DIMENSION_MIN (ClassVar[int]): The smallest width, height, column or row count.
        DIMENSION_COUNT (ClassVar[int]): The number of values of a size.
        viewport (Optional[Tuple[int, int]]): The width and the height of the screen, in pixels.
        terminal (Optional[Tuple[int, int]]): The columns and the rows of the terminal.
    """

    DIMENSION_MIN: ClassVar[int] = 1
    DIMENSION_COUNT: ClassVar[int] = 2

    viewport: Optional[Tuple[int, int]] = Field(default=None, description="The width and height of the screen.")
    terminal: Optional[Tuple[int, int]] = Field(default=None, description="The columns and rows of the terminal.")

    ############################
    # Internal Helpers Methods #
    ############################

    @staticmethod
    def _size(value: JsonValue) -> Optional[Tuple[int, int]]:
        """Check a pair of integers of at least ``DIMENSION_MIN``.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[Tuple[int, int]]: The pair, or ``None`` for a refused value.
        """
        if not isinstance(value, (list, tuple)) or len(value) != PersonaDevice.DIMENSION_COUNT:
            return None
        first = QaModel._count(value[0], PersonaDevice.DIMENSION_MIN)
        second = QaModel._count(value[1], PersonaDevice.DIMENSION_MIN)
        if first is None or second is None:
            return None
        return (first, second)

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("viewport", mode="before")
    def validate_viewport(cls, value: JsonValue) -> Optional[Tuple[int, int]]:
        """Check that ``viewport`` is a pair of positive integers, or ``None``.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[Tuple[int, int]]: The pair, or ``None`` for the default.

        Raises:
            SEPersonaDeviceInvalidViewport: If the value is not a pair of positive integers.
        """
        if value is None:
            return None
        size = cls._size(value)
        if size is None:
            raise SEPersonaDeviceInvalidViewport(
                f"Invalid viewport: {value!r}.",
                f"Must be a width and a height, each an integer of at least {cls.DIMENSION_MIN}.",
            )
        return size

    @field_validator("terminal", mode="before")
    def validate_terminal(cls, value: JsonValue) -> Optional[Tuple[int, int]]:
        """Check that ``terminal`` is a pair of positive integers, or ``None``.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[Tuple[int, int]]: The pair, or ``None`` for the default.

        Raises:
            SEPersonaDeviceInvalidTerminal: If the value is not a pair of positive integers.
        """
        if value is None:
            return None
        size = cls._size(value)
        if size is None:
            raise SEPersonaDeviceInvalidTerminal(
                f"Invalid terminal: {value!r}.",
                f"Must be columns and rows, each an integer of at least {cls.DIMENSION_MIN}.",
            )
        return size

    @model_validator(mode="after")
    def validate_sizes(self) -> PersonaDevice:  # noqa: N804
        """Check that at least one of the two sizes is given.

        Returns:
            PersonaDevice: The device.

        Raises:
            SEPersonaDeviceNoSize: If neither ``viewport`` nor ``terminal`` is given.
        """
        if self.viewport is None and self.terminal is None:
            raise SEPersonaDeviceNoSize("Invalid viewport and terminal: neither is given.", "Must give at least one.")
        return self
