from __future__ import annotations

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.module.rule.efficiency.analyst.exception import SEEfficiencyAnalystAnswerInvalidReport


class EfficiencyAnalystAnswer(BaseModel):
    """The structured answer of the efficiency analyst, the report it wrote.

    Attributes:
        model_config (ConfigDict): Forbids extra keys and freezes the model.
        report (str): The text of the efficiency report, in Markdown.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    report: str = Field(description="The text of the efficiency report, in Markdown.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("report", mode="before")
    def validate_report(cls, value: JsonValue) -> str:
        """Check that ``report`` is a non-blank string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped report.

        Raises:
            SEEfficiencyAnalystAnswerInvalidReport: If the value is no string or is blank.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SEEfficiencyAnalystAnswerInvalidReport(f"Invalid report: {value!r}.", "Must be a non-empty string.")
        return text
