from __future__ import annotations

# Standard library imports
from typing import Dict, List, Optional, Set, Tuple

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.model.engine.managed.drift.finding.enums import DriftState
from hscaffold.model.engine.managed.drift.finding.finding import DriftFinding
from hscaffold.model.engine.managed.drift.report.exception import SEDriftReportInvalidFindings


class DriftReport(BaseModel):
    """The verdict of one drift check of one scope, with its findings sorted by path.

    Attributes:
        findings (List[DriftFinding]): The files found hand-edited, missing or unreadable: one state per
            path, no repeated detail, sorted by path.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    findings: List[DriftFinding] = Field(
        default_factory=list,
        description="The drift findings of the check: one state per path, no repeated detail, sorted by path.",
    )

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("findings", mode="before")
    def validate_findings(cls, value: JsonValue) -> List[DriftFinding]:
        """Check that ``findings`` holds drift findings, one state per path, and sort them.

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
                f"Invalid findings: {value!r}.",
                "Must be a list of drift findings with one state per path and no repeated detail.",
            )
        findings: List[DriftFinding] = []
        for item in value:
            if isinstance(item, DriftFinding):
                findings.append(item)
            elif isinstance(item, dict):
                findings.append(DriftFinding.model_validate(item))
            else:
                raise SEDriftReportInvalidFindings(
                    f"Invalid findings: {value!r}.",
                    "Must be a list of drift findings with one state per path and no repeated detail.",
                )
        states: Dict[str, DriftState] = {}
        seen: Set[Tuple[str, Optional[str]]] = set()
        clash = False
        for finding in findings:
            key = (finding.path, finding.detail)
            if key in seen or states.setdefault(finding.path, finding.state) != finding.state:
                clash = True
            seen.add(key)
        if clash:
            raise SEDriftReportInvalidFindings(
                f"Invalid findings: {value!r}.",
                "Must be a list of drift findings with one state per path and no repeated detail.",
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
