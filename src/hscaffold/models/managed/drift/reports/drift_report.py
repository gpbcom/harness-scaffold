from __future__ import annotations

# Standard library imports
from typing import List

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.exceptions.enums import ExitCode
from hscaffold.models.managed.drift.findings.drift_finding import DriftFinding
from hscaffold.models.managed.drift.reports.exceptions import SEDriftReportInvalidFindings


class DriftReport(BaseModel):
    """The verdict of one drift check of one scope, with its findings sorted by path.

    Attributes:
        findings (List[DriftFinding]): The files found hand-edited, missing or unreadable, sorted by path.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    findings: List[DriftFinding] = Field(
        default_factory=list, description="The drift findings of the check, sorted by path, one per path."
    )

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("findings", mode="before")
    def validate_findings(cls, value: JsonValue) -> List[DriftFinding]:
        """Check that ``findings`` holds drift findings with distinct paths and sort them by path.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[DriftFinding]: The findings, sorted by path.

        Raises:
            SEDriftReportInvalidFindings: If the value is no list or tuple of findings, or two share a path.
        """
        if value is None:
            return []
        if not isinstance(value, (list, tuple)):
            raise SEDriftReportInvalidFindings(
                f"Invalid findings: {value!r}.", "Must be a list of drift findings with distinct paths."
            )
        findings: List[DriftFinding] = []
        for item in value:
            if isinstance(item, DriftFinding):
                findings.append(item)
            elif isinstance(item, dict):
                findings.append(DriftFinding.model_validate(item))
            else:
                raise SEDriftReportInvalidFindings(
                    f"Invalid findings: {value!r}.", "Must be a list of drift findings with distinct paths."
                )
        paths = [finding.path for finding in findings]
        if len(set(paths)) != len(paths):
            raise SEDriftReportInvalidFindings(
                f"Invalid findings: {value!r}.", "Must be a list of drift findings with distinct paths."
            )
        return sorted(findings, key=lambda finding: finding.path)

    @property
    def is_clean(self) -> bool:
        """Tell whether the check found no drift.

        Returns:
            bool: ``True`` when there is no finding.
        """
        return not self.findings

    @property
    def exit_code(self) -> ExitCode:
        """Give the exit code of the check.

        Returns:
            ExitCode: ``SUCCESS`` when the report is clean, ``FAILURE`` otherwise.
        """
        return ExitCode.SUCCESS if self.is_clean else ExitCode.FAILURE
