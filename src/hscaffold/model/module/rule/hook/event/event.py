from __future__ import annotations

# Standard library imports
from pathlib import PurePath
from typing import List, Optional, Union

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.module.rule.hook.enums import HookKind, HookMode, HookName
from hscaffold.model.module.rule.hook.event.exception import (
    SEHookEventInvalidAgentId,
    SEHookEventInvalidCommand,
    SEHookEventInvalidCwd,
    SEHookEventInvalidMode,
    SEHookEventInvalidName,
    SEHookEventInvalidPaths,
    SEHookEventInvalidTool,
    SEHookEventInvalidToolName,
)


class HookEvent(BaseModel):
    """One event an AI coding tool sends to a hook.

    Attributes:
        model_config (ConfigDict): Forbids extra keys, freezes the model, validates the defaults, and reads and
            writes the keys in kebab-case (D38).
        name (HookName): The hook the tool calls.
        tool (str): The AI coding tool's id.
        cwd (str): The working folder the tool sent.
        paths (List[str]): The POSIX paths relative to ``cwd``.
        agent_id (Optional[str]): The agent that sent the event, if any.
        mode (HookMode): Whether the hook runs locally or in the CI.
        command (Optional[str]): The shell command about to run, if any, kept as sent.
        tool_name (Optional[str]): The name of the tool the event is about, if any.
    """

    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        validate_default=True,
        alias_generator=lambda name: name.replace("_", "-"),
        validate_by_alias=True,
        validate_by_name=True,
        serialize_by_alias=True,
    )

    name: HookName = Field(description="The hook the tool calls.")
    tool: str = Field(description="The AI coding tool's id.")
    cwd: str = Field(description="The working folder the tool sent.")
    paths: List[str] = Field(default_factory=list, description="The POSIX paths relative to cwd.")
    agent_id: Optional[str] = Field(default=None, description="The agent that sent the event, if any.")
    mode: HookMode = Field(default=HookMode.LOCAL, description="Whether the hook runs locally or in the CI.")
    command: Optional[str] = Field(default=None, description="The shell command about to run, if any.")
    tool_name: Optional[str] = Field(default=None, description="The name of the tool the event is about, if any.")

    @field_validator("name", mode="before")
    def validate_name(cls, value: JsonValue) -> HookName:
        """Check that the name is a known hook.

        Args:
            value (JsonValue): The raw name.

        Returns:
            HookName: The hook name.

        Raises:
            SEHookEventInvalidName: If the value is not valid.
        """
        if isinstance(value, HookName):
            return value
        if not isinstance(value, str) or value not in {item.value for item in HookName}:
            raise SEHookEventInvalidName(
                f"Invalid name: {value!r}.",
                "Must be one of check-touched, format-edited, guard-confirm, guard-git, guard-ownership, "
                "guard-role, notify or sync-branches.",
            )
        return HookName(value)

    @field_validator("tool", mode="before")
    def validate_tool(cls, value: JsonValue) -> str:
        """Check that the tool id is a non-empty string.

        Args:
            value (JsonValue): The raw tool.

        Returns:
            str: The stripped tool id.

        Raises:
            SEHookEventInvalidTool: If the value is not valid.
        """
        if not isinstance(value, str) or not value.strip():
            raise SEHookEventInvalidTool(f"Invalid tool: {value!r}.", "Must be a non-empty string.")
        return value.strip()

    @field_validator("cwd", mode="before")
    def validate_cwd(cls, value: Union[JsonValue, PurePath]) -> str:
        """Check that the working folder is a non-empty string.

        Args:
            value (Union[JsonValue, PurePath]): The raw cwd, a string or a path.

        Returns:
            str: The stripped working folder.

        Raises:
            SEHookEventInvalidCwd: If the value is not valid.
        """
        if isinstance(value, PurePath):
            value = str(value)
        if not isinstance(value, str) or not value.strip():
            raise SEHookEventInvalidCwd(f"Invalid cwd: {value!r}.", "Must be a non-empty string.")
        return value.strip()

    @field_validator("paths", mode="before")
    def validate_paths(cls, value: JsonValue) -> List[str]:
        """Check that the paths are a list of non-empty strings.

        Args:
            value (JsonValue): The raw paths.

        Returns:
            List[str]: The stripped paths, empty if None.

        Raises:
            SEHookEventInvalidPaths: If the value is not valid.
        """
        if value is None:
            return []
        if not isinstance(value, (list, tuple)) or not all(isinstance(item, str) and item.strip() for item in value):
            raise SEHookEventInvalidPaths(f"Invalid paths: {value!r}.", "Must be a list of non-empty strings.")
        return [str(item).strip() for item in value]

    @field_validator("agent_id", mode="before")
    def validate_agent_id(cls, value: JsonValue) -> Optional[str]:
        """Check that the agent id is a non-empty string or None.

        Args:
            value (JsonValue): The raw agent id.

        Returns:
            Optional[str]: The stripped agent id, or None.

        Raises:
            SEHookEventInvalidAgentId: If the value is not valid.
        """
        if value is None:
            return None
        if not isinstance(value, str) or not value.strip():
            raise SEHookEventInvalidAgentId(f"Invalid agent_id: {value!r}.", "Must be a non-empty string.")
        return value.strip()

    @field_validator("mode", mode="before")
    def validate_mode(cls, value: JsonValue) -> HookMode:
        """Check that the mode is a known one.

        Args:
            value (JsonValue): The raw mode.

        Returns:
            HookMode: The mode, local if None.

        Raises:
            SEHookEventInvalidMode: If the value is not valid.
        """
        if value is None:
            return HookMode.LOCAL
        if isinstance(value, HookMode):
            return value
        if not isinstance(value, str) or value not in {item.value for item in HookMode}:
            raise SEHookEventInvalidMode(f"Invalid mode: {value!r}.", "Must be one of ci or local.")
        return HookMode(value)

    @field_validator("command", mode="before")
    def validate_command(cls, value: JsonValue) -> Optional[str]:
        """Check that the command is a non-blank string or None.

        Args:
            value (JsonValue): The raw command.

        Returns:
            Optional[str]: The command as sent, or None.

        Raises:
            SEHookEventInvalidCommand: If the value is not valid.
        """
        if value is None:
            return None
        if not isinstance(value, str) or not value.strip():
            raise SEHookEventInvalidCommand(f"Invalid command: {value!r}.", "Must be a non-blank string.")
        return value

    @field_validator("tool_name", mode="before")
    def validate_tool_name(cls, value: JsonValue) -> Optional[str]:
        """Check that the tool name is a non-blank string or None.

        Args:
            value (JsonValue): The raw tool name.

        Returns:
            Optional[str]: The stripped tool name, or None.

        Raises:
            SEHookEventInvalidToolName: If the value is not valid.
        """
        if value is None:
            return None
        if not isinstance(value, str) or not value.strip():
            raise SEHookEventInvalidToolName(f"Invalid tool_name: {value!r}.", "Must be a non-blank string.")
        return value.strip()

    @property
    def kind(self) -> HookKind:
        """The kind of moment the hook runs at.

        Returns:
            HookKind: The kind of the hook's name.
        """
        match self.name:
            case HookName.GUARD_GIT | HookName.GUARD_CONFIRM:
                return HookKind.BEFORE_SHELL
            case HookName.GUARD_OWNERSHIP:
                return HookKind.BEFORE_WRITE
            case HookName.FORMAT_EDITED:
                return HookKind.AFTER_WRITE
            case HookName.CHECK_TOUCHED:
                return HookKind.AGENT_STOP
            case HookName.SYNC_BRANCHES:
                return HookKind.SESSION_START
            case HookName.GUARD_ROLE:
                return HookKind.BEFORE_TOOL
            case HookName.NOTIFY:
                return HookKind.NOTIFICATION
