from __future__ import annotations

# Standard library imports
from typing import List

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator, model_validator

# First-party imports
from hscaffold.model.module.spec.generation.verdict.exception import (
    SEGenerationVerdictInconsistent,
    SEGenerationVerdictInvalidAccepted,
    SEGenerationVerdictInvalidPath,
    SEGenerationVerdictInvalidUnsourced,
)


class GenerationVerdict(BaseModel):
    """A reviewer's verdict on one generated page.

    Attributes:
        model_config (ConfigDict): Forbids extra keys, freezes the model, validates the defaults, and reads and
            writes the keys in kebab-case (D38).
        path (str): The posix path of the page, relative to the project root.
        accepted (bool): Whether the reviewer accepted the page.
        unsourced (List[str]): The statements of the page that the record does not hold.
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

    path: str = Field(description="The posix path of the page, relative to the project root.")
    accepted: bool = Field(description="Whether the reviewer accepted the page.")
    unsourced: List[str] = Field(default=[], description="The statements of the page that the record does not hold.")

    @field_validator("path", mode="before")
    def validate_path(cls, value: JsonValue) -> str:
        """Check that ``path`` is a relative posix path and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped path.

        Raises:
            SEGenerationVerdictInvalidPath: If the value is no string, is empty, absolute,
                has a backslash or a drive letter, or has an empty, ``.`` or ``..`` segment.
        """
        text = value.strip() if isinstance(value, str) else ""
        segments = text.split("/")
        if (
            not text
            or text.startswith("/")
            or "\\" in text
            or text[1:2] == ":"
            or any(segment in ("", ".", "..") for segment in segments)
        ):
            raise SEGenerationVerdictInvalidPath(
                f"Invalid path: {value!r}.",
                "Must be a posix path relative to the project root, without a drive, empty, . or .. segment.",
            )
        return text

    @field_validator("accepted", mode="before")
    def validate_accepted(cls, value: JsonValue) -> bool:
        """Check that ``accepted`` is a real bool.

        Args:
            value (JsonValue): The raw input.

        Returns:
            bool: The flag.

        Raises:
            SEGenerationVerdictInvalidAccepted: If the value is no bool.
        """
        if not isinstance(value, bool):
            raise SEGenerationVerdictInvalidAccepted(f"Invalid accepted: {value!r}.", "Must be true or false.")
        return value

    @field_validator("unsourced", mode="before")
    def validate_unsourced(cls, value: JsonValue) -> List[str]:
        """Check that ``unsourced`` is a list of non-empty strings, strip them, and turn ``None`` into the default.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[str]: The stripped statements.

        Raises:
            SEGenerationVerdictInvalidUnsourced: If the value is no list or holds an empty or non-string item.
        """
        if value is None:
            return []
        if not isinstance(value, list):
            raise SEGenerationVerdictInvalidUnsourced(f"Invalid unsourced: {value!r}.", "Must be a list of strings.")
        statements = []
        for item in value:
            text = item.strip() if isinstance(item, str) else ""
            if not text:
                raise SEGenerationVerdictInvalidUnsourced(
                    f"Invalid unsourced[]: {item!r}.", "Must be a non-empty string."
                )
            statements.append(text)
        return statements

    @model_validator(mode="after")
    def validate_consistency(self) -> GenerationVerdict:  # noqa: N804
        """Check that an accepted page lists no unsourced statement.

        Returns:
            GenerationVerdict: The verdict, unchanged.

        Raises:
            SEGenerationVerdictInconsistent: If the page is accepted and ``unsourced`` is not empty.
        """
        if self.accepted and self.unsourced:
            raise SEGenerationVerdictInconsistent(
                "Invalid verdict: an accepted page lists unsourced statements.", "Must list none, or refuse the page."
            )
        return self
