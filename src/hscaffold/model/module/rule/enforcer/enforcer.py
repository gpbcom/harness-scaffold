from __future__ import annotations

# Standard library imports
from typing import Optional

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, ValidationError, field_validator, model_validator

# First-party imports
from hscaffold.model.module.rule.enforcer.command.command import EnforcerCommand
from hscaffold.model.module.rule.enforcer.command.exception import SEInvalidEnforcerCommandException
from hscaffold.model.module.rule.enforcer.exception import (
    SEEnforcerInvalidCommand,
    SEEnforcerInvalidKind,
    SEEnforcerInvalidPath,
    SEEnforcerInvalidPattern,
    SEEnforcerInvalidWhat,
    SEEnforcerMisplacedField,
    SEEnforcerNoCommand,
    SEEnforcerNoPath,
    SEEnforcerNoPattern,
)
from hscaffold.model.module.rule.enforcer.pattern.exception import SEInvalidEnforcerPatternException
from hscaffold.model.module.rule.enforcer.pattern.pattern import EnforcerPattern
from hscaffold.model.module.rule.enums import EnforcerKind


class Enforcer(BaseModel):
    """One thing that enforces a rule: its kind, its path, what it does and how it runs on a file.

    Attributes:
        kind (EnforcerKind): The kind of enforcer.
        path (Optional[str]): The enforcer's path, relative to the repository, with forward slashes. Not needed
            for a ``command`` or a ``pattern`` enforcer.
        what (str): What the enforcer does, on one line.
        command (Optional[EnforcerCommand]): The tool a ``command`` enforcer runs, or a ``test`` enforcer's.
        pattern (Optional[EnforcerPattern]): The pattern a ``pattern`` enforcer looks for.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    kind: EnforcerKind = Field(description="The kind of enforcer.")
    path: Optional[str] = Field(
        default=None, description="The enforcer's path, relative to the repository, with forward slashes."
    )
    what: str = Field(description="What the enforcer does, on one line.")
    command: Optional[EnforcerCommand] = Field(default=None, description="The tool the enforcer runs on a file.")
    pattern: Optional[EnforcerPattern] = Field(default=None, description="The pattern the enforcer looks for.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("kind", mode="before")
    def validate_kind(cls, value: JsonValue) -> EnforcerKind:
        """Check that ``kind`` is an enforcer kind or its value.

        Args:
            value (JsonValue): The raw input.

        Returns:
            EnforcerKind: The kind.

        Raises:
            SEEnforcerInvalidKind: If the value is no kind.
        """
        if isinstance(value, EnforcerKind):
            return value
        allowed = [kind.value for kind in EnforcerKind]
        if isinstance(value, str) and value in allowed:
            return EnforcerKind(value)
        raise SEEnforcerInvalidKind(f"Invalid kind: {value!r}.", f"Must be one of {', '.join(allowed)}.")

    @field_validator("path", mode="before")
    def validate_path(cls, value: JsonValue) -> Optional[str]:
        """Check that ``path`` is a relative path, strip it and use forward slashes.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[str]: The path, or ``None`` when there is none.

        Raises:
            SEEnforcerInvalidPath: If the value is no string, is empty, is absolute, holds a drive letter or has a
                ``..`` segment.
        """
        if value is None:
            return None
        text = value.strip().replace("\\", "/") if isinstance(value, str) else ""
        drive = len(text) >= 2 and text[0].isascii() and text[0].isalpha() and text[1] == ":"
        if not text or text.startswith("/") or drive or ".." in text.split("/"):
            raise SEEnforcerInvalidPath(
                f"Invalid path: {value!r}.",
                "Must be a non-empty path relative to the repository, with no drive letter and no '..' segment.",
            )
        return text

    @field_validator("what", mode="before")
    def validate_what(cls, value: JsonValue) -> str:
        """Check that ``what`` is one non-empty line and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped text.

        Raises:
            SEEnforcerInvalidWhat: If the value is no string, is empty or holds several lines.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text or "\n" in text or "\r" in text:
            raise SEEnforcerInvalidWhat(f"Invalid what: {value!r}.", "Must be a non-empty string on one line.")
        return text

    @field_validator("command", mode="before")
    def validate_command(cls, value: JsonValue) -> Optional[EnforcerCommand]:
        """Check that ``command`` is a command line, a mapping or an ``EnforcerCommand``.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[EnforcerCommand]: The command, or ``None`` when there is none.

        Raises:
            SEEnforcerInvalidCommand: If the value is of another type or the command refuses it.
        """
        if value is None or isinstance(value, EnforcerCommand):
            return value
        try:
            if isinstance(value, str):
                return EnforcerCommand(line=value)
            if isinstance(value, dict):
                return EnforcerCommand.model_validate(value)
        except (SEInvalidEnforcerCommandException, ValidationError) as error:
            raise SEEnforcerInvalidCommand(
                f"Invalid command: {value!r}.", "Must be a command line or a valid command mapping."
            ) from error
        raise SEEnforcerInvalidCommand(
            f"Invalid command: {value!r}.", "Must be a command line or a valid command mapping."
        )

    @field_validator("pattern", mode="before")
    def validate_pattern(cls, value: JsonValue) -> Optional[EnforcerPattern]:
        """Check that ``pattern`` is an expression, a mapping or an ``EnforcerPattern``.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[EnforcerPattern]: The pattern, or ``None`` when there is none.

        Raises:
            SEEnforcerInvalidPattern: If the value is of another type or the pattern refuses it.
        """
        if value is None or isinstance(value, EnforcerPattern):
            return value
        try:
            if isinstance(value, str):
                return EnforcerPattern(expression=value)
            if isinstance(value, dict):
                return EnforcerPattern.model_validate(value)
        except (SEInvalidEnforcerPatternException, ValidationError) as error:
            raise SEEnforcerInvalidPattern(
                f"Invalid pattern: {value!r}.", "Must be an expression or a valid pattern mapping."
            ) from error
        raise SEEnforcerInvalidPattern(
            f"Invalid pattern: {value!r}.", "Must be an expression or a valid pattern mapping."
        )

    @model_validator(mode="after")
    def validate_kind_fields(self) -> Enforcer:  # noqa: N804
        """Check that the path, the command and the pattern fit the kind.

        Returns:
            Enforcer: The enforcer itself.

        Raises:
            SEEnforcerNoPath: If the kind needs a path and there is none.
            SEEnforcerNoCommand: If a ``command`` enforcer has no command.
            SEEnforcerNoPattern: If a ``pattern`` enforcer has no pattern.
            SEEnforcerMisplacedField: If a command or a pattern sits on a kind that does not take it.
        """
        if self.kind.needs_path and self.path is None:
            raise SEEnforcerNoPath(f"Missing path for kind {self.kind.value!r}.", "Must name a file of the repository.")
        if self.kind is EnforcerKind.COMMAND and self.command is None:
            raise SEEnforcerNoCommand("Missing command for kind 'command'.", "Must give the command to run.")
        if self.kind is EnforcerKind.PATTERN and self.pattern is None:
            raise SEEnforcerNoPattern("Missing pattern for kind 'pattern'.", "Must give the pattern to look for.")
        if self.command is not None and self.kind not in (EnforcerKind.COMMAND, EnforcerKind.TEST):
            raise SEEnforcerMisplacedField(
                f"Misplaced command on kind {self.kind.value!r}.", "A command belongs to kinds 'command' and 'test'."
            )
        if self.pattern is not None and self.kind is not EnforcerKind.PATTERN:
            raise SEEnforcerMisplacedField(
                f"Misplaced pattern on kind {self.kind.value!r}.", "A pattern belongs to kind 'pattern'."
            )
        return self

    @property
    def provable(self) -> bool:
        """Tell whether the enforcer can run on one file.

        Returns:
            bool: ``True`` for a ``pattern``, ``command`` or ``structure`` enforcer,
                and for a ``test`` enforcer with a command.
        """
        match self.kind:
            case EnforcerKind.PATTERN | EnforcerKind.COMMAND | EnforcerKind.STRUCTURE:
                return True
            case EnforcerKind.TEST:
                return self.command is not None
            case _:
                return False
