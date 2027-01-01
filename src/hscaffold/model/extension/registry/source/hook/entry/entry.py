from __future__ import annotations

# Standard library imports
import re
from shlex import split
from typing import ClassVar, List, Union

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.extension.adapter.ai.run.enums import AgentTool
from hscaffold.model.extension.registry.source.hook.entry.exception import (
    SEPackHookEntryInvalidCommand,
    SEPackHookEntryInvalidEvent,
    SEPackHookEntryInvalidMatcher,
    SEPackHookEntryInvalidName,
    SEPackHookEntryInvalidTimeout,
)
from hscaffold.model.extension.registry.source.hook.enums import PackHookEvent


class PackHookEntry(BaseModel):
    """One hook of a hook pack, as tool-neutral data (REQ-T01-12).

    Attributes:
        NAME_PATTERN (ClassVar[str]): The pattern of a hook name, kebab-case.
        TIMEOUT_S_MIN (ClassVar[int]): The shortest time out, in seconds.
        TIMEOUT_S_MAX (ClassVar[int]): The longest time out, in seconds.
        name (str): The name of the hook.
        event (PackHookEvent): The moment the hook runs.
        matcher (List[AgentTool]): The tools the hook applies to, every tool when empty.
        command (str): The command the hook runs, on one line.
        timeout_s (int): The time out of the command in seconds, keyed ``timeout-s``.
    """

    NAME_PATTERN: ClassVar[str] = r"^[a-z0-9]+(-[a-z0-9]+)*$"
    TIMEOUT_S_MIN: ClassVar[int] = 1
    TIMEOUT_S_MAX: ClassVar[int] = 600

    model_config = ConfigDict(extra="forbid", frozen=True, populate_by_name=True, serialize_by_alias=True)

    name: str = Field(description="The name of the hook, in kebab-case.")
    event: PackHookEvent = Field(description="The moment the hook runs.")
    matcher: List[AgentTool] = Field(
        default_factory=list, description="The tools the hook applies to, every tool when empty."
    )
    command: str = Field(description="The command the hook runs, on one line.")
    timeout_s: int = Field(alias="timeout-s", description="The time out of the command, in seconds.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @property
    def executable(self) -> str:
        """Give the program the command starts.

        Returns:
            str: The first word of ``command``, split as a POSIX shell would.
        """
        return split(self.command)[0]

    @field_validator("name", mode="before")
    def validate_name(cls, value: JsonValue) -> str:
        """Check that ``name`` is kebab-case and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped name.

        Raises:
            SEPackHookEntryInvalidName: If the value is no kebab-case string.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not re.fullmatch(cls.NAME_PATTERN, text):
            raise SEPackHookEntryInvalidName(
                f"Invalid name: {value!r}.", "Must be lower-case words of letters and digits joined by hyphens."
            )
        return text

    @field_validator("event", mode="before")
    def validate_event(cls, value: JsonValue) -> PackHookEvent:
        """Check that ``event`` is a hook event or its value.

        Args:
            value (JsonValue): The raw input.

        Returns:
            PackHookEvent: The event.

        Raises:
            SEPackHookEntryInvalidEvent: If the value is no event.
        """
        allowed: List[str] = [event.value for event in PackHookEvent]
        if isinstance(value, str) and value in allowed:
            return PackHookEvent(value)
        raise SEPackHookEntryInvalidEvent(f"Invalid event: {value!r}.", f"Must be one of {', '.join(allowed)}.")

    @field_validator("matcher", mode="before")
    def validate_matcher(cls, value: JsonValue) -> List[AgentTool]:
        """Check that ``matcher`` lists agent tools, each once.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[AgentTool]: The tools, none for ``None``.

        Raises:
            SEPackHookEntryInvalidMatcher: If the value is no list of distinct agent tools.
        """
        if value is None:
            return []
        allowed: List[str] = [tool.value for tool in AgentTool]
        if isinstance(value, list):
            names: List[str] = [item for item in value if isinstance(item, str) and item in allowed]
            if len(names) == len(value) and len(set(names)) == len(names):
                return [AgentTool(name) for name in names]
        raise SEPackHookEntryInvalidMatcher(
            f"Invalid matcher: {value!r}.", f"Must be a list of distinct tools among {', '.join(allowed)}."
        )

    @field_validator("command", mode="before")
    def validate_command(cls, value: JsonValue) -> str:
        """Check that ``command`` is one line a shell can split and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped command.

        Raises:
            SEPackHookEntryInvalidCommand: If the value is no such command.
        """
        text = value.strip() if isinstance(value, str) else ""
        refusal = SEPackHookEntryInvalidCommand(
            f"Invalid command: {value!r}.", "Must be one non-empty line that starts with a program, quotes closed."
        )
        if len(text.splitlines()) != 1:
            raise refusal
        try:
            words: List[str] = split(text)
        except ValueError as error:
            raise refusal from error
        if not words or not words[0]:
            raise refusal
        return text

    @field_validator("timeout_s", mode="before")
    def validate_timeout_s(cls, value: Union[JsonValue, int]) -> int:
        """Check that ``timeout-s`` is a whole number of seconds within its bounds.

        Args:
            value (Union[JsonValue, int]): The raw input.

        Returns:
            int: The time out.

        Raises:
            SEPackHookEntryInvalidTimeout: If the value is no integer within the bounds.
        """
        if isinstance(value, int) and not isinstance(value, bool) and cls.TIMEOUT_S_MIN <= value <= cls.TIMEOUT_S_MAX:
            return value
        raise SEPackHookEntryInvalidTimeout(
            f"Invalid timeout-s: {value!r}.",
            f"Must be a whole number in [{cls.TIMEOUT_S_MIN}, {cls.TIMEOUT_S_MAX}].",
        )
