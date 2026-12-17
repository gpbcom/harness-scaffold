from __future__ import annotations

# Standard library imports
import re
from typing import ClassVar

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, ValidationInfo, field_validator, model_validator

# First-party imports
from hscaffold.model.module.rule.example.exception import (
    SERuleExamplesInvalidBroken,
    SERuleExamplesInvalidClean,
    SERuleExamplesSamePath,
)


class RuleExamples(BaseModel):
    """The broken and the clean example of a rule.

    Attributes:
        DRIVE_PATTERN (ClassVar[str]): The pattern of a path that starts with a drive letter.
        broken (str): The project-relative path of the example the rule refuses.
        clean (str): The project-relative path of the example the rule accepts.
    """

    DRIVE_PATTERN: ClassVar[str] = r"^[A-Za-z]:"

    model_config = ConfigDict(extra="forbid", frozen=True, validate_default=True)

    broken: str = Field(default="", description="The project-relative path of the broken example.")
    clean: str = Field(default="", description="The project-relative path of the clean example.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("broken", "clean", mode="before")
    def validate_paths(cls, value: JsonValue, info: ValidationInfo) -> str:
        """Check that ``broken`` and ``clean`` are relative paths and normalise them.

        Args:
            value (JsonValue): The raw input.
            info (ValidationInfo): The field being validated.

        Returns:
            str: The stripped path, with ``/`` separators.

        Raises:
            SERuleExamplesInvalidBroken: If ``broken`` is no relative path.
            SERuleExamplesInvalidClean: If ``clean`` is no relative path.
        """
        text = value.strip().replace("\\", "/") if isinstance(value, str) else ""
        if not text or text.startswith("/") or re.match(cls.DRIVE_PATTERN, text) or ".." in text.split("/"):
            exception = SERuleExamplesInvalidBroken if info.field_name == "broken" else SERuleExamplesInvalidClean
            raise exception(f"Invalid {info.field_name}: {value!r}.", "Must be a relative path without '..'.")
        return text

    @model_validator(mode="after")
    def validate_distinct(self) -> RuleExamples:  # noqa: N804
        """Check that the broken and the clean example are two files.

        Returns:
            RuleExamples: The model itself.

        Raises:
            SERuleExamplesSamePath: If both paths are equal.
        """
        if self.broken == self.clean:
            raise SERuleExamplesSamePath(f"Invalid examples: {self.broken!r} twice.", "Must be two files.")
        return self
