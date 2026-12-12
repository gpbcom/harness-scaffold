from __future__ import annotations

# Standard library imports
from typing import List

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, ValidationError, field_validator

# First-party imports
from hscaffold.exceptions import SEInvalidModelException
from hscaffold.models.rules.entries.entry import RuleEntry
from hscaffold.models.rules.findings.finding import RuleFinding
from hscaffold.models.rules.registries.registry import EnforcementRegistry
from hscaffold.models.rules.reports.exceptions import (
    SERuleReportInvalidEntries,
    SERuleReportInvalidFindings,
    SERuleReportInvalidPageCount,
    SERuleReportInvalidRegistry,
    SERuleReportInvalidRegistryPath,
    SERuleReportInvalidStatementLinesMax,
)


class RuleReport(BaseModel):
    """The report of the check of the rules: what was read and the gaps found.

    Attributes:
        entries (List[RuleEntry]): The rules of the index.
        page_count (int): The number of rule pages read.
        registry_path (str): The path of the enforcement registry that was read.
        registry (EnforcementRegistry): The enforcers of each rule.
        statement_lines_max (int): The most lines a statement may have.
        findings (List[RuleFinding]): The gaps found, in order.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    entries: List[RuleEntry] = Field(default_factory=list, description="The rules of the index.")
    page_count: int = Field(default=0, description="The number of rule pages read.")
    registry_path: str = Field(
        default="", validate_default=True, description="The path of the enforcement registry that was read."
    )
    registry: EnforcementRegistry = Field(
        default_factory=EnforcementRegistry, description="The enforcers of each rule."
    )
    statement_lines_max: int = Field(default=3, description="The most lines a statement may have.")
    findings: List[RuleFinding] = Field(default_factory=list, description="The gaps found, in order.")

    ############################
    # Publicly Exposed Methods #
    ############################

    @field_validator("entries", mode="before")
    def validate_entries(cls, value: JsonValue) -> List[RuleEntry]:
        """Check that ``entries`` is a list of rule entries, ``None`` giving an empty list.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[RuleEntry]: The entries.

        Raises:
            SERuleReportInvalidEntries: If the value is no list or an item is no entry.
        """
        if value is None:
            return []
        if not isinstance(value, list):
            raise SERuleReportInvalidEntries(f"Invalid entries: {value!r}.", "Must be a list of rule entries.")
        entries: List[RuleEntry] = []
        for item in value:
            try:
                entries.append(RuleEntry.model_validate(item))
            except (SEInvalidModelException, ValidationError) as error:
                raise SERuleReportInvalidEntries(f"Invalid entry: {item!r}.", "Must be a rule entry.") from error
        return entries

    @field_validator("page_count", mode="before")
    def validate_page_count(cls, value: JsonValue) -> int:
        """Check that ``page_count`` is an integer of at least 0, ``None`` giving 0.

        Args:
            value (JsonValue): The raw input.

        Returns:
            int: The count.

        Raises:
            SERuleReportInvalidPageCount: If the value is a boolean, no integer or below 0.
        """
        if value is None:
            return 0
        if isinstance(value, bool) or not isinstance(value, int) or value < 0:
            raise SERuleReportInvalidPageCount(f"Invalid page_count: {value!r}.", "Must be an integer of at least 0.")
        return value

    @field_validator("registry_path", mode="before")
    def validate_registry_path(cls, value: JsonValue) -> str:
        """Check that ``registry_path`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped path.

        Raises:
            SERuleReportInvalidRegistryPath: If the value is no string or is empty.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SERuleReportInvalidRegistryPath(f"Invalid registry_path: {value!r}.", "Must be a non-empty string.")
        return text

    @field_validator("registry", mode="before")
    def validate_registry(cls, value: JsonValue) -> EnforcementRegistry:
        """Check that ``registry`` is an enforcement registry, ``None`` giving an empty one.

        Args:
            value (JsonValue): The raw input.

        Returns:
            EnforcementRegistry: The registry.

        Raises:
            SERuleReportInvalidRegistry: If the value is no registry.
        """
        if value is None:
            return EnforcementRegistry()
        try:
            return EnforcementRegistry.model_validate(value)
        except (SEInvalidModelException, ValidationError) as error:
            raise SERuleReportInvalidRegistry(
                f"Invalid registry: {value!r}.", "Must be an enforcement registry."
            ) from error

    @field_validator("statement_lines_max", mode="before")
    def validate_statement_lines_max(cls, value: JsonValue) -> int:
        """Check that ``statement_lines_max`` is an integer of at least 1, ``None`` giving 3.

        Args:
            value (JsonValue): The raw input.

        Returns:
            int: The limit.

        Raises:
            SERuleReportInvalidStatementLinesMax: If the value is a boolean, no integer or below 1.
        """
        if value is None:
            return 3
        if isinstance(value, bool) or not isinstance(value, int) or value < 1:
            raise SERuleReportInvalidStatementLinesMax(
                f"Invalid statement_lines_max: {value!r}.", "Must be an integer of at least 1."
            )
        return value

    @field_validator("findings", mode="before")
    def validate_findings(cls, value: JsonValue) -> List[RuleFinding]:
        """Check that ``findings`` is a list of findings, ``None`` giving an empty list.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[RuleFinding]: The findings.

        Raises:
            SERuleReportInvalidFindings: If the value is no list or an item is no finding.
        """
        if value is None:
            return []
        if not isinstance(value, list):
            raise SERuleReportInvalidFindings(f"Invalid findings: {value!r}.", "Must be a list of findings.")
        findings: List[RuleFinding] = []
        for item in value:
            try:
                findings.append(RuleFinding.model_validate(item))
            except (SEInvalidModelException, ValidationError) as error:
                raise SERuleReportInvalidFindings(f"Invalid finding: {item!r}.", "Must be a finding.") from error
        return findings

    @property
    def passed(self) -> bool:
        """Tell whether the check found no gap.

        Returns:
            bool: ``True`` when there is no finding.
        """
        return not self.findings

    def findings_of(self, rule_id: str) -> List[RuleFinding]:
        """Return the findings of one rule.

        Args:
            rule_id (str): The rule's id.

        Returns:
            List[RuleFinding]: The findings of that rule, in order.
        """
        return [finding for finding in self.findings if finding.rule_id == rule_id]
