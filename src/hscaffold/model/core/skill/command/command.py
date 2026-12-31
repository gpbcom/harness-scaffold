from __future__ import annotations

# Standard library imports
from re import fullmatch
from typing import ClassVar, List

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator, model_validator

# First-party imports
from hscaffold.model.core.skill.command.enums import CommandKind
from hscaffold.model.core.skill.command.exception import (
    SEHarnessCommandInvalidArguments,
    SEHarnessCommandInvalidConfirms,
    SEHarnessCommandInvalidKind,
    SEHarnessCommandInvalidName,
    SEHarnessCommandInvalidNeedsScheduler,
    SEHarnessCommandInvalidSideEffects,
    SEHarnessCommandInvalidSummary,
    SEHarnessCommandInvalidWords,
    SEHarnessCommandNoWords,
)


class HarnessCommand(BaseModel):
    """One command of the harness, which a person runs as a skill or in a terminal (REQ-T13-10).

    Attributes:
        NAME_PATTERN (ClassVar[str]): What a name matches, kebab-case.
        WORD_PATTERN (ClassVar[str]): What each word of the command line matches.
        EXECUTABLE (ClassVar[str]): The console script every command line starts with.
        name (str): The skill name of a person command, or the own name of a terminal one.
        words (List[str]): The words after ``hscaffold``.
        arguments (str): The usage of the arguments shown to the person.
        kind (CommandKind): Who runs the command.
        confirms (bool): Whether the command asks the person a confirmation.
        summary (str): One sentence that says what the command does.
        side_effects (bool): Whether the command has side effects outside the working copy, keyed ``side-effects``.
        needs_scheduler (bool): Whether the skill is rendered only for a tool whose desktop profile names a scheduler,
            keyed ``needs-scheduler``.
    """

    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        validate_by_alias=True,
        validate_by_name=True,
        serialize_by_alias=True,
    )

    NAME_PATTERN: ClassVar[str] = r"^[a-z][a-z0-9]*(-[a-z0-9]+)*$"
    WORD_PATTERN: ClassVar[str] = r"^[a-z][a-z0-9-]*$"
    EXECUTABLE: ClassVar[str] = "hscaffold"

    name: str = Field(description="The skill name of a person command, or the own name of a terminal one.")
    words: List[str] = Field(default_factory=list, description="The words after hscaffold.")
    arguments: str = Field(default="", description="The usage of the arguments shown to the person.")
    kind: CommandKind = Field(description="Who runs the command.")
    confirms: bool = Field(default=False, description="Whether the command asks the person a confirmation.")
    summary: str = Field(description="One sentence that says what the command does.")
    side_effects: bool = Field(
        default=False,
        alias="side-effects",
        description="Whether the command has side effects outside the working copy.",
    )
    needs_scheduler: bool = Field(
        default=False,
        alias="needs-scheduler",
        description="Whether the skill is rendered only for a tool whose desktop profile names a scheduler.",
    )

    @field_validator("name", mode="before")
    def validate_name(cls, value: JsonValue) -> str:
        """Check the name.

        Args:
            value (JsonValue): The raw name.

        Returns:
            str: The stripped name.

        Raises:
            SEHarnessCommandInvalidName: If it is not a kebab-case string.
        """
        if isinstance(value, str) and fullmatch(cls.NAME_PATTERN, value.strip()):
            return value.strip()
        raise SEHarnessCommandInvalidName(
            f"Invalid name: {value!r}.",
            "Must be a kebab-case name, such as tickets-approve.",
        )

    @field_validator("words", mode="before")
    def validate_words(cls, value: JsonValue) -> List[str]:
        """Check the words of the command line.

        Args:
            value (JsonValue): The raw list, or None.

        Returns:
            List[str]: The words, or an empty list.

        Raises:
            SEHarnessCommandInvalidWords: If it is not a list of words.
        """
        if value is None:
            return []
        if isinstance(value, list) and all(
            isinstance(word, str) and fullmatch(cls.WORD_PATTERN, word) for word in value
        ):
            return [str(word) for word in value]
        raise SEHarnessCommandInvalidWords(
            f"Invalid words: {value!r}.",
            "Must be a list of lower-case words with no space or underscore, such as ticket and approve.",
        )

    @field_validator("arguments", mode="before")
    def validate_arguments(cls, value: JsonValue) -> str:
        """Check the usage of the arguments.

        Args:
            value (JsonValue): The raw usage, or None.

        Returns:
            str: The stripped usage, which may be empty.

        Raises:
            SEHarnessCommandInvalidArguments: If it is not a string.
        """
        if value is None:
            return ""
        if isinstance(value, str):
            return value.strip()
        raise SEHarnessCommandInvalidArguments(
            f"Invalid arguments: {value!r}.",
            "Must be a string, such as <refs>.",
        )

    @field_validator("kind", mode="before")
    def validate_kind(cls, value: JsonValue) -> CommandKind:
        """Check the kind.

        Args:
            value (JsonValue): The raw kind, or a ``CommandKind``.

        Returns:
            CommandKind: The kind.

        Raises:
            SEHarnessCommandInvalidKind: If it is not a listed kind.
        """
        if isinstance(value, str) and value.strip() in [kind.value for kind in CommandKind]:
            return CommandKind(value.strip())
        raise SEHarnessCommandInvalidKind(
            f"Invalid kind: {value!r}.",
            "Must be one of: person, terminal.",
        )

    @field_validator("confirms", mode="before")
    def validate_confirms(cls, value: JsonValue) -> bool:
        """Check whether the command asks a confirmation.

        Args:
            value (JsonValue): The raw flag, or None.

        Returns:
            bool: The flag, ``False`` for None.

        Raises:
            SEHarnessCommandInvalidConfirms: If it is not a boolean.
        """
        if value is None:
            return False
        if isinstance(value, bool):
            return value
        raise SEHarnessCommandInvalidConfirms(
            f"Invalid confirms: {value!r}.",
            "Must be true or false.",
        )

    @field_validator("summary", mode="before")
    def validate_summary(cls, value: JsonValue) -> str:
        """Check the summary.

        Args:
            value (JsonValue): The raw summary.

        Returns:
            str: The stripped summary.

        Raises:
            SEHarnessCommandInvalidSummary: If it is not a non-empty string.
        """
        if isinstance(value, str) and value.strip():
            return value.strip()
        raise SEHarnessCommandInvalidSummary(
            f"Invalid summary: {value!r}.",
            "Must be one sentence that says what the command does.",
        )

    @field_validator("side_effects", mode="before")
    def validate_side_effects(cls, value: JsonValue) -> bool:
        """Check whether the command has side effects.

        Args:
            value (JsonValue): The raw flag, or None.

        Returns:
            bool: The flag, ``False`` for None.

        Raises:
            SEHarnessCommandInvalidSideEffects: If it is not a boolean.
        """
        if value is None:
            return False
        if isinstance(value, bool):
            return value
        raise SEHarnessCommandInvalidSideEffects(
            f"Invalid side-effects: {value!r}.",
            "Must be true or false.",
        )

    @field_validator("needs_scheduler", mode="before")
    def validate_needs_scheduler(cls, value: JsonValue) -> bool:
        """Check whether the command needs a scheduler.

        Args:
            value (JsonValue): The raw flag, or None.

        Returns:
            bool: The flag, ``False`` for None.

        Raises:
            SEHarnessCommandInvalidNeedsScheduler: If it is not a boolean.
        """
        if value is None:
            return False
        if isinstance(value, bool):
            return value
        raise SEHarnessCommandInvalidNeedsScheduler(
            f"Invalid needs-scheduler: {value!r}.",
            "Must be true or false.",
        )

    @model_validator(mode="after")
    def validate_person_words(self) -> HarnessCommand:  # noqa: N804
        """Check that a command a person runs has words.

        Returns:
            HarnessCommand: The model.

        Raises:
            SEHarnessCommandNoWords: If a person command has no words.
        """
        if self.kind is CommandKind.PERSON and not self.words:
            raise SEHarnessCommandNoWords(
                f"Invalid words: {self.words!r}.",
                f"Must be the words after hscaffold, since a person runs {self.name}.",
            )
        return self

    ############################
    # Publicly Exposed Methods #
    ############################

    def line(self) -> str:
        """Give the command line, without its arguments.

        Returns:
            str: ``hscaffold`` followed by the words, joined by single spaces.
        """
        return " ".join([self.EXECUTABLE, *self.words])
