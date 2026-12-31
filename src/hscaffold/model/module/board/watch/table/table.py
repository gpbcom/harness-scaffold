from __future__ import annotations

# Standard library imports
from typing import List

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.module.board.watch.table.exception import (
    SEWatchTableInvalidClosed,
    SEWatchTableInvalidHeld,
    SEWatchTableInvalidReachable,
    SEWatchTableInvalidSetAside,
    SEWatchTableInvalidWatches,
)
from hscaffold.model.module.board.watch.watch import PullRequestWatch


class WatchTable(BaseModel):
    """The watched pull requests after one round of reading (E-F6-04).

    Attributes:
        model_config (ConfigDict): Forbids extra keys, freezes the model and reads aliases and field names.
        watches (List[PullRequestWatch]): The open pull requests.
        closed (List[int]): The numbers merged or closed since the last round.
        set_aside (List[str]): The file names of the watches set aside.
        held (List[str]): Lines the engine wrote.
        reachable (bool): Whether the host answered.
    """

    model_config = ConfigDict(extra="forbid", frozen=True, populate_by_name=True)

    watches: List[PullRequestWatch] = Field(default_factory=list, description="The open pull requests.")
    closed: List[int] = Field(default_factory=list, description="The numbers merged or closed since the last round.")
    set_aside: List[str] = Field(
        default_factory=list, alias="set-aside", description="The file names of the watches set aside."
    )
    held: List[str] = Field(default_factory=list, description="Lines the engine wrote.")
    reachable: bool = Field(default=True, description="Whether the host answered.")

    @field_validator("watches", mode="before")
    def validate_watches(cls, value: JsonValue) -> JsonValue:
        """Check that ``watches`` is a list of watches or their mappings.

        Args:
            value (JsonValue): The raw input.

        Returns:
            JsonValue: The items, for Pydantic to build.

        Raises:
            SEWatchTableInvalidWatches: If the value is refused.
        """
        if value is None:
            return []
        if not isinstance(value, (list, tuple)) or not all(
            isinstance(item, (dict, PullRequestWatch)) for item in value
        ):
            raise SEWatchTableInvalidWatches(f"Invalid watches: {value!r}.", "Must be a list of watches.")
        return list(value)

    @field_validator("closed", mode="before")
    def validate_closed(cls, value: JsonValue) -> List[int]:
        """Check that ``closed`` is a list of pull request numbers.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[int]: The numbers.

        Raises:
            SEWatchTableInvalidClosed: If the value is refused.
        """
        if value is None:
            return []
        must = "Must be a list of pull request numbers."
        if not isinstance(value, (list, tuple)):
            raise SEWatchTableInvalidClosed(f"Invalid closed: {value!r}.", must)
        numbers = [
            item
            for item in value
            if isinstance(item, int) and not isinstance(item, bool) and item >= PullRequestWatch.NUMBER_MIN
        ]
        if len(numbers) != len(value):
            raise SEWatchTableInvalidClosed(f"Invalid closed: {value!r}.", must)
        return numbers

    @field_validator("set_aside", mode="before")
    def validate_set_aside(cls, value: JsonValue) -> List[str]:
        """Check that ``set_aside`` is a list of non-empty strings and strip each.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[str]: The stripped texts.

        Raises:
            SEWatchTableInvalidSetAside: If the value is refused.
        """
        if value is None:
            return []
        if not isinstance(value, (list, tuple)):
            raise SEWatchTableInvalidSetAside(f"Invalid set_aside: {value!r}.", "Must be a list of non-empty strings.")
        texts = [item.strip() for item in value if isinstance(item, str) and item.strip()]
        if len(texts) != len(value):
            raise SEWatchTableInvalidSetAside(f"Invalid set_aside: {value!r}.", "Must be a list of non-empty strings.")
        return texts

    @field_validator("held", mode="before")
    def validate_held(cls, value: JsonValue) -> List[str]:
        """Check that ``held`` is a list of non-empty strings and strip each.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[str]: The stripped texts.

        Raises:
            SEWatchTableInvalidHeld: If the value is refused.
        """
        if value is None:
            return []
        if not isinstance(value, (list, tuple)):
            raise SEWatchTableInvalidHeld(f"Invalid held: {value!r}.", "Must be a list of non-empty strings.")
        texts = [item.strip() for item in value if isinstance(item, str) and item.strip()]
        if len(texts) != len(value):
            raise SEWatchTableInvalidHeld(f"Invalid held: {value!r}.", "Must be a list of non-empty strings.")
        return texts

    @field_validator("reachable", mode="before")
    def validate_reachable(cls, value: JsonValue) -> bool:
        """Check that ``reachable`` is a boolean.

        Args:
            value (JsonValue): The raw input.

        Returns:
            bool: The boolean.

        Raises:
            SEWatchTableInvalidReachable: If the value is refused.
        """
        if value is None:
            return True
        if not isinstance(value, bool):
            raise SEWatchTableInvalidReachable(f"Invalid reachable: {value!r}.", "Must be true or false.")
        return value
