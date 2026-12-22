from __future__ import annotations

# Standard library imports
import re
from typing import ClassVar

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, ValidationInfo, field_validator, model_validator

# First-party imports
from hscaffold.model.module.board.issue.enums import CustomerIssueKind
from hscaffold.model.module.board.issue.label.exception import (
    SEIssueLabelsDuplicateLabel,
    SEIssueLabelsInvalidColour,
    SEIssueLabelsInvalidLabel,
)


class IssueLabels(BaseModel):
    """The labels the board puts on a customer issue, the board-issue section of ``conf/app.yaml``.

    Attributes:
        COLOUR_PATTERN (ClassVar[str]): The pattern of a colour, six lower-case hexadecimal digits.
        approval_label (str): The label of an issue that awaits a maintainer's approval.
        approval_colour (str): The colour of the approval label.
        bug_label (str): The label of a bug a customer reported.
        bug_colour (str): The colour of the bug label.
        feature_label (str): The label of a feature a customer asked for.
        feature_colour (str): The colour of the feature label.
    """

    COLOUR_PATTERN: ClassVar[str] = r"^[0-9a-f]{6}$"

    model_config = ConfigDict(extra="forbid", frozen=True, populate_by_name=True, validate_default=True)

    approval_label: str = Field(
        default="needs-maintainer-approval",
        alias="approval-label",
        description="The label of an issue that awaits a maintainer's approval.",
    )
    approval_colour: str = Field(
        default="b60205", alias="approval-colour", description="The colour of the approval label."
    )
    bug_label: str = Field(
        default="USER-REPORTED-BUG", alias="bug-label", description="The label of a bug a customer reported."
    )
    bug_colour: str = Field(default="d73a4a", alias="bug-colour", description="The colour of the bug label.")
    feature_label: str = Field(
        default="USER-FEATURE-REQUEST",
        alias="feature-label",
        description="The label of a feature a customer asked for.",
    )
    feature_colour: str = Field(
        default="a2eeef", alias="feature-colour", description="The colour of the feature label."
    )

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("approval_label", "bug_label", "feature_label", mode="before")
    def validate_label(cls, value: JsonValue, info: ValidationInfo) -> str:
        """Check that a label is a non-empty string, or default it.

        Args:
            value (JsonValue): The raw label.
            info (ValidationInfo): The field being validated.

        Returns:
            str: The stripped label, or the field's default for ``None``.

        Raises:
            SEIssueLabelsInvalidLabel: If the value is not a non-empty string.
        """
        name = str(info.field_name)
        if value is None:
            return str(cls.model_fields[name].default)
        if not isinstance(value, str) or not value.strip():
            raise SEIssueLabelsInvalidLabel(
                f"Invalid {name}: {value!r}.",
                "Must be a non-empty string.",
            )
        return value.strip()

    @field_validator("approval_colour", "bug_colour", "feature_colour", mode="before")
    def validate_colour(cls, value: JsonValue, info: ValidationInfo) -> str:
        """Check that a colour is six hexadecimal digits, or default it.

        Args:
            value (JsonValue): The raw colour.
            info (ValidationInfo): The field being validated.

        Returns:
            str: The lower-case colour without its leading ``#``, or the field's default for ``None``.

        Raises:
            SEIssueLabelsInvalidColour: If the value is not six hexadecimal digits.
        """
        name = str(info.field_name)
        if value is None:
            return str(cls.model_fields[name].default)
        colour = value.strip().removeprefix("#").lower() if isinstance(value, str) else ""
        if not re.fullmatch(cls.COLOUR_PATTERN, colour):
            raise SEIssueLabelsInvalidColour(
                f"Invalid {name}: {value!r}.",
                "Must be six hexadecimal digits, with an optional leading #.",
            )
        return colour

    @model_validator(mode="after")
    def validate_labels(self) -> IssueLabels:  # noqa: N804
        """Check that the approval label is none of the kind labels.

        Returns:
            IssueLabels: The labels themselves.

        Raises:
            SEIssueLabelsDuplicateLabel: If the approval label equals the bug or the feature label.
        """
        if self.approval_label in (self.bug_label, self.feature_label):
            raise SEIssueLabelsDuplicateLabel(
                f"Invalid approval_label: {self.approval_label!r}.",
                "Must differ from the bug label and the feature label.",
            )
        return self

    def label_of(self, kind: CustomerIssueKind) -> str:
        """Return the label of a kind of issue.

        Args:
            kind (CustomerIssueKind): The kind of issue.

        Returns:
            str: The bug label or the feature label.
        """
        match kind:
            case CustomerIssueKind.BUG:
                return self.bug_label
            case CustomerIssueKind.FEATURE:
                return self.feature_label

    def colour_of(self, kind: CustomerIssueKind) -> str:
        """Return the colour of the label of a kind of issue.

        Args:
            kind (CustomerIssueKind): The kind of issue.

        Returns:
            str: The bug colour or the feature colour.
        """
        match kind:
            case CustomerIssueKind.BUG:
                return self.bug_colour
            case CustomerIssueKind.FEATURE:
                return self.feature_colour
