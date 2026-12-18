from __future__ import annotations

# Third-party imports
from pydantic import Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.module.qa.model import QaModel
from hscaffold.model.module.qa.release.verdict.exception import SEReleaseVerdictInvalidReport
from hscaffold.model.module.qa.verdict.model import VerdictModel


class ReleaseVerdict(VerdictModel):
    """The verdict the fleet sends to the release pipeline.

    Attributes:
        report (str): The link to the report, a relative path with ``/`` or an HTTP or HTTPS address.
    """

    report: str = Field(description="The link to the report.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("report", mode="before")
    def validate_report(cls, value: JsonValue) -> str:
        """Check that ``report`` is a relative path or an HTTP or HTTPS address and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped link.

        Raises:
            SEReleaseVerdictInvalidReport: If the value is refused.

        Notes:
            - A link holds a ``/``, so a bare file name is refused.
        """
        text = cls._link(value)
        if text is None or QaModel.PATH_SEPARATOR not in text:
            raise SEReleaseVerdictInvalidReport(
                f"Invalid report: {value!r}.", "Must be a relative path with / or an http or https address."
            )
        return text
