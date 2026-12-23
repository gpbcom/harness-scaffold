from __future__ import annotations

# Standard library imports
from typing import ClassVar

# Third-party imports
from pydantic import Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.core.config.board.exception import SEBoardConfigInvalidCloseDone
from hscaffold.model.core.config.harness_section import HarnessSection


class BoardConfig(HarnessSection):
    """The ``board`` section of harness.yaml.

    Attributes:
        SECTION (ClassVar[str]): The dotted path of the section, ``board``.
        close_done (bool): Whether the items of what is done are closed, ``true`` by default.
    """

    SECTION: ClassVar[str] = "board"

    close_done: bool = Field(default=True, description="Whether the items of what is done are closed.")

    @field_validator("close_done", mode="before")
    def validate_close_done(cls, value: JsonValue) -> JsonValue:
        """Check that ``close-done`` is true or false.

        Args:
            value (JsonValue): The raw setting, or ``None``.

        Returns:
            JsonValue: ``True`` for ``None``, else the boolean.

        Raises:
            SEBoardConfigInvalidCloseDone: If the value is neither ``None`` nor a boolean.
        """
        if value is None:
            return True
        if isinstance(value, bool):
            return value
        raise SEBoardConfigInvalidCloseDone(f"Invalid board.close-done: {value!r}.", "Must be true or false.")
