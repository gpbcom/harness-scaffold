from __future__ import annotations

# Standard library imports
from typing import ClassVar, Optional

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, ValidationInfo, field_validator, model_validator

# First-party imports
from hscaffold.model.extension.pack.relative.path.path import RelativePath
from hscaffold.model.module.adoption.rule.secret.secret import SecretText
from hscaffold.model.module.adoption.rule.source.enums import RuleSourceKind
from hscaffold.model.module.adoption.rule.source.exception import (
    SERuleSourceInvalidExcerpt,
    SERuleSourceInvalidKind,
    SERuleSourceInvalidLineEnd,
    SERuleSourceInvalidLineStart,
    SERuleSourceInvalidPath,
    SERuleSourceInvalidReadBy,
    SERuleSourceInvalidSetting,
    SERuleSourceInvalidTool,
)


class RuleSource(BaseModel):
    """Where an extracted rule comes from: one file and line, one host setting, or one piece of inferred evidence.

    Attributes:
        model_config (ConfigDict): Forbids extra keys, freezes the model, validates the defaults, and reads and
            writes the keys in kebab-case (D38), by Python name too.
        EXCERPT_LENGTH_MAX (ClassVar[int]): The most characters an excerpt holds.
        LINE_MIN (ClassVar[int]): The first line number of a file.
        kind (RuleSourceKind): The kind of place the rule comes from.
        path (str): The file's path relative to the project root, with ``/``, or the host resource of a branch
            protection.
        line_start (Optional[int]): The first line of the rule in the file.
        line_end (Optional[int]): The last line of the rule, at least ``line_start``.
        setting (Optional[str]): The key path of a configuration setting.
        excerpt (Optional[str]): The text of the rule, without any secret.
        read_by (str): The id of the pack or adapter that read the source.
        tool (Optional[str]): The tool whose file it is.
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

    EXCERPT_LENGTH_MAX: ClassVar[int] = 200
    LINE_MIN: ClassVar[int] = 1

    kind: RuleSourceKind = Field(description="The kind of place the rule comes from.")
    path: str = Field(description="The relative path of the file with /, or the host resource of a branch protection.")
    line_start: Optional[int] = Field(default=None, description="The first line of the rule in the file.")
    line_end: Optional[int] = Field(default=None, description="The last line of the rule, at least line-start.")
    setting: Optional[str] = Field(default=None, description="The key path of a configuration setting.")
    excerpt: Optional[str] = Field(default=None, description="The text of the rule, at most 200 characters.")
    read_by: str = Field(description="The id of the pack or adapter that read the source.")
    tool: Optional[str] = Field(default=None, description="The tool whose file it is.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("kind", mode="before")
    def validate_kind(cls, value: JsonValue) -> RuleSourceKind:
        """Check that ``kind`` is a rule source kind or its value.

        Args:
            value (JsonValue): The raw input.

        Returns:
            RuleSourceKind: The kind.

        Raises:
            SERuleSourceInvalidKind: If the value is no rule source kind.
        """
        if isinstance(value, RuleSourceKind):
            return value
        allowed = [kind.value for kind in RuleSourceKind]
        if isinstance(value, str) and value.strip() in allowed:
            return RuleSourceKind(value.strip())
        raise SERuleSourceInvalidKind(f"Invalid kind: {value!r}.", f"Must be one of {', '.join(allowed)}.")

    @field_validator("path", mode="before")
    def validate_path(cls, value: JsonValue) -> str:
        """Check that ``path`` is a non-empty text without a secret, and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped path.

        Raises:
            SERuleSourceInvalidPath: If the value is no string, is empty or holds a secret.
        """
        if not isinstance(value, str) or not value.strip():
            raise SERuleSourceInvalidPath(f"Invalid path: {value!r}.", "Must be a non-empty string.")
        text = value.strip()
        if SecretText().holds_secret(text):
            raise SERuleSourceInvalidPath("Invalid path: it holds a secret.", "Remove the secret from the path.")
        return text

    @field_validator("line_start", "line_end", mode="before")
    def validate_lines(cls, value: JsonValue, info: ValidationInfo) -> Optional[int]:
        """Keep ``None`` and check that any other line number is an integer of 1 or more.

        Args:
            value (JsonValue): The raw input.
            info (ValidationInfo): The field being validated.

        Returns:
            Optional[int]: ``None``, or the line number.

        Raises:
            SERuleSourceInvalidLineStart: If ``line-start`` is neither ``None`` nor an integer of 1 or more.
            SERuleSourceInvalidLineEnd: If ``line-end`` is neither ``None`` nor an integer of 1 or more.
        """
        if value is None:
            return None
        if isinstance(value, int) and not isinstance(value, bool) and value >= cls.LINE_MIN:
            return value
        exception = SERuleSourceInvalidLineStart if info.field_name == "line_start" else SERuleSourceInvalidLineEnd
        name = "line-start" if info.field_name == "line_start" else "line-end"
        raise exception(f"Invalid {name}: {value!r}.", f"Must be an integer of {cls.LINE_MIN} or more, or None.")

    @field_validator("setting", mode="before")
    def validate_setting(cls, value: JsonValue) -> Optional[str]:
        """Check that ``setting`` is a non-empty text without a secret, and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[str]: ``None``, or the stripped text.

        Raises:
            SERuleSourceInvalidSetting: If the value is no string, is empty, holds a secret.
        """
        if value is None:
            return None
        if not isinstance(value, str) or not value.strip():
            raise SERuleSourceInvalidSetting(f"Invalid setting: {value!r}.", "Must be a non-empty string or None.")
        text = value.strip()
        if SecretText().holds_secret(text):
            raise SERuleSourceInvalidSetting("Invalid setting: it holds a secret.", "Remove the secret from the text.")
        return text

    @field_validator("excerpt", mode="before")
    def validate_excerpt(cls, value: JsonValue) -> Optional[str]:
        """Check that ``excerpt`` is a non-empty text without a secret, and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[str]: ``None``, or the stripped text.

        Raises:
            SERuleSourceInvalidExcerpt: If the value is no string, is empty, holds a secret or is too long.
        """
        if value is None:
            return None
        if not isinstance(value, str) or not value.strip():
            raise SERuleSourceInvalidExcerpt(f"Invalid excerpt: {value!r}.", "Must be a non-empty string or None.")
        text = value.strip()
        if SecretText().holds_secret(text):
            raise SERuleSourceInvalidExcerpt("Invalid excerpt: it holds a secret.", "Remove the secret from the text.")
        if len(text) > cls.EXCERPT_LENGTH_MAX:
            raise SERuleSourceInvalidExcerpt(
                "Invalid excerpt: it is too long.", f"Must be at most {cls.EXCERPT_LENGTH_MAX} characters."
            )
        return text

    @field_validator("read_by", mode="before")
    def validate_read_by(cls, value: JsonValue) -> str:
        """Check that ``read-by`` is a non-empty text without a secret, and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped text.

        Raises:
            SERuleSourceInvalidReadBy: If the value is no string, is empty, holds a secret.
        """
        if not isinstance(value, str) or not value.strip():
            raise SERuleSourceInvalidReadBy(f"Invalid read-by: {value!r}.", "Must be a non-empty string.")
        text = value.strip()
        if SecretText().holds_secret(text):
            raise SERuleSourceInvalidReadBy("Invalid read-by: it holds a secret.", "Remove the secret from the text.")
        return text

    @field_validator("tool", mode="before")
    def validate_tool(cls, value: JsonValue) -> Optional[str]:
        """Check that ``tool`` is a non-empty text without a secret, and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[str]: ``None``, or the stripped text.

        Raises:
            SERuleSourceInvalidTool: If the value is no string, is empty, holds a secret.
        """
        if value is None:
            return None
        if not isinstance(value, str) or not value.strip():
            raise SERuleSourceInvalidTool(f"Invalid tool: {value!r}.", "Must be a non-empty string or None.")
        text = value.strip()
        if SecretText().holds_secret(text):
            raise SERuleSourceInvalidTool("Invalid tool: it holds a secret.", "Remove the secret from the text.")
        return text

    @model_validator(mode="after")
    def validate_source(self) -> RuleSource:  # noqa: N804
        """Check ``path`` against ``kind`` and the order of the lines.

        Returns:
            RuleSource: The source, unchanged.

        Raises:
            SERuleSourceInvalidPath: If the path is no relative path and the kind is not a branch protection.
            SERuleSourceInvalidLineEnd: If ``line-end`` has no ``line-start`` or comes before it.
        """
        if self.kind == RuleSourceKind.BRANCH_PROTECTION:
            if "\\" in self.path or ".." in self.path.split("/"):
                raise SERuleSourceInvalidPath(
                    f"Invalid path: {self.path!r}.", "Must be a host resource with / separators and no .. part."
                )
        elif not RelativePath().is_relative(self.path, allow_root=False):
            raise SERuleSourceInvalidPath(
                f"Invalid path: {self.path!r}.", "Must be a relative path with / separators and no .. part."
            )
        if self.line_end is not None:
            if self.line_start is None:
                raise SERuleSourceInvalidLineEnd("Invalid line-end: there is no line-start.", "Add a line-start.")
            if self.line_end < self.line_start:
                raise SERuleSourceInvalidLineEnd(
                    f"Invalid line-end: {self.line_end!r}.", f"Must be at least line-start, {self.line_start}."
                )
        return self
