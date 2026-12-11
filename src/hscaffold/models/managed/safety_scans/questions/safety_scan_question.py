from __future__ import annotations

# Standard library imports
from typing import ClassVar, List

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.models.managed.safety_scans.enums import SafetyScanAnswer
from hscaffold.models.managed.safety_scans.findings.safety_scan_finding import SafetyScanFinding
from hscaffold.models.managed.safety_scans.questions.exceptions import (
    SESafetyScanQuestionInvalidFinding,
    SESafetyScanQuestionInvalidOptions,
)


class SafetyScanQuestion(BaseModel):
    """The question asked about one finding: options with the recommended one first (D47).

    Attributes:
        OPTIONS_MIN (ClassVar[int]): The fewest options.
        OPTIONS_MAX (ClassVar[int]): The most options.
        model_config (ConfigDict): Forbids extra keys, freezes the model, validates the defaults, and reads and
            writes the keys in kebab-case (D38).
        finding (SafetyScanFinding): The finding the question is about.
        options (List[SafetyScanAnswer]): The answers offered, the recommended one first.
    """

    OPTIONS_MIN: ClassVar[int] = 2
    OPTIONS_MAX: ClassVar[int] = 4

    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        validate_default=True,
        alias_generator=lambda name: name.replace("_", "-"),
        validate_by_alias=True,
        validate_by_name=True,
        serialize_by_alias=True,
    )

    finding: SafetyScanFinding = Field(default=None, description="The finding the question is about.")  # type: ignore[assignment]
    options: List[SafetyScanAnswer] = Field(
        default_factory=lambda: [SafetyScanAnswer.SKIP, SafetyScanAnswer.WRITE, SafetyScanAnswer.OTHER],
        description="The answers offered, the recommended one first.",
    )

    ############################
    # Publicly Exposed Methods #
    ############################

    @property
    def recommended(self) -> SafetyScanAnswer:
        """Return the recommended answer.

        Returns:
            SafetyScanAnswer: The first option.
        """
        return self.options[0]

    @field_validator("finding", mode="before")
    def validate_finding(cls, value: JsonValue) -> SafetyScanFinding:
        """Check that ``finding`` is a finding or a mapping that validates as one.

        Args:
            value (JsonValue): The raw input.

        Returns:
            SafetyScanFinding: The finding.

        Raises:
            SESafetyScanQuestionInvalidFinding: If the value is neither a finding nor a mapping.
        """
        if isinstance(value, SafetyScanFinding):
            return value
        if isinstance(value, dict):
            return SafetyScanFinding.model_validate(value)
        raise SESafetyScanQuestionInvalidFinding(f"Invalid finding: {value!r}.", "Must be a safety scan finding.")

    @field_validator("options", mode="before")
    def validate_options(cls, value: JsonValue) -> List[SafetyScanAnswer]:
        """Check the options, and turn ``None`` into the default.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[SafetyScanAnswer]: The options.

        Raises:
            SESafetyScanQuestionInvalidOptions: If the value is no list, holds no answer, is too short or too
                long, repeats an answer or lacks ``write`` or ``other``.
        """
        if value is None:
            return [SafetyScanAnswer.SKIP, SafetyScanAnswer.WRITE, SafetyScanAnswer.OTHER]
        allowed = [answer.value for answer in SafetyScanAnswer]
        if not isinstance(value, list) or any(
            not isinstance(item, SafetyScanAnswer) and not (isinstance(item, str) and item in allowed) for item in value
        ):
            raise SESafetyScanQuestionInvalidOptions(
                f"Invalid options: {value!r}.", f"Must be a list of answers among {', '.join(allowed)}."
            )
        options = [SafetyScanAnswer(str(item)) for item in value]
        if (
            not cls.OPTIONS_MIN <= len(options) <= cls.OPTIONS_MAX
            or len(set(options)) != len(options)
            or SafetyScanAnswer.WRITE not in options
            or SafetyScanAnswer.OTHER not in options
        ):
            raise SESafetyScanQuestionInvalidOptions(
                f"Invalid options: {value!r}.",
                f"Must hold {cls.OPTIONS_MIN} to {cls.OPTIONS_MAX} distinct answers, with write and other.",
            )
        return options
