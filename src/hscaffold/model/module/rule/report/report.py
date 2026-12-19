from __future__ import annotations

# Standard library imports
from typing import List, Optional

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, ValidationError, field_validator

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.rule.budget.measure.measure import BudgetMeasure
from hscaffold.model.module.rule.definition.definition import RuleDefinition
from hscaffold.model.module.rule.entry.entry import RuleEntry
from hscaffold.model.module.rule.finding.finding import RuleFinding
from hscaffold.model.module.rule.pack.backlog.backlog import RuleBacklog
from hscaffold.model.module.rule.registry.registry import EnforcementRegistry
from hscaffold.model.module.rule.report.exception import (
    SERuleReportInvalidBacklogs,
    SERuleReportInvalidBudget,
    SERuleReportInvalidDefinitions,
    SERuleReportInvalidEntries,
    SERuleReportInvalidFindings,
    SERuleReportInvalidPageCount,
    SERuleReportInvalidQuestions,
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
        questions (List[RuleFinding]): The clarification questions, which never fail the check.
        definitions (List[RuleDefinition]): The rule files read.
        budget (Optional[BudgetMeasure]): The byte budget measure, ``None`` when it was not measured.
        backlogs (List[RuleBacklog]): The backlog of each rule that has one, after the check.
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
    questions: List[RuleFinding] = Field(
        default_factory=list, description="The clarification questions, which never fail the check."
    )
    definitions: List[RuleDefinition] = Field(default_factory=list, description="The rule files read.")
    budget: Optional[BudgetMeasure] = Field(
        default=None, description="The byte budget measure, None when it was not measured."
    )
    backlogs: List[RuleBacklog] = Field(
        default_factory=list, description="The backlog of each rule that has one, after the check."
    )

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

    @field_validator("questions", mode="before")
    def validate_questions(cls, value: JsonValue) -> List[RuleFinding]:
        """Check that ``questions`` is a list of findings, ``None`` giving an empty list.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[RuleFinding]: The questions.

        Raises:
            SERuleReportInvalidQuestions: If the value is no list or an item is no finding.
        """
        if value is None:
            return []
        if not isinstance(value, list):
            raise SERuleReportInvalidQuestions(f"Invalid questions: {value!r}.", "Must be a list of findings.")
        questions: List[RuleFinding] = []
        for item in value:
            try:
                questions.append(RuleFinding.model_validate(item))
            except (SEInvalidModelException, ValidationError) as error:
                raise SERuleReportInvalidQuestions(f"Invalid question: {item!r}.", "Must be a finding.") from error
        return questions

    @field_validator("definitions", mode="before")
    def validate_definitions(cls, value: JsonValue) -> List[RuleDefinition]:
        """Check that ``definitions`` is a list of rule definitions, ``None`` giving an empty list.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[RuleDefinition]: The definitions.

        Raises:
            SERuleReportInvalidDefinitions: If the value is no list or an item is no definition.
        """
        if value is None:
            return []
        if not isinstance(value, list):
            raise SERuleReportInvalidDefinitions(
                f"Invalid definitions: {value!r}.", "Must be a list of rule definitions."
            )
        definitions: List[RuleDefinition] = []
        for item in value:
            try:
                definitions.append(RuleDefinition.model_validate(item))
            except (SEInvalidModelException, ValidationError) as error:
                raise SERuleReportInvalidDefinitions(
                    f"Invalid definition: {item!r}.", "Must be a rule definition."
                ) from error
        return definitions

    @field_validator("budget", mode="before")
    def validate_budget(cls, value: JsonValue) -> Optional[BudgetMeasure]:
        """Check that ``budget`` is a budget measure, ``None`` staying ``None``.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[BudgetMeasure]: The measure, or ``None``.

        Raises:
            SERuleReportInvalidBudget: If the value is no budget measure.
        """
        if value is None:
            return None
        try:
            return BudgetMeasure.model_validate(value)
        except (SEInvalidModelException, ValidationError) as error:
            raise SERuleReportInvalidBudget(f"Invalid budget: {value!r}.", "Must be a budget measure.") from error

    @field_validator("backlogs", mode="before")
    def validate_backlogs(cls, value: JsonValue) -> List[RuleBacklog]:
        """Check that ``backlogs`` is a list of rule backlogs, ``None`` giving an empty list.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[RuleBacklog]: The backlogs.

        Raises:
            SERuleReportInvalidBacklogs: If the value is no list or an item is no backlog.
        """
        if value is None:
            return []
        if not isinstance(value, list):
            raise SERuleReportInvalidBacklogs(f"Invalid backlogs: {value!r}.", "Must be a list of rule backlogs.")
        backlogs: List[RuleBacklog] = []
        for item in value:
            try:
                backlogs.append(RuleBacklog.model_validate(item))
            except (SEInvalidModelException, ValidationError) as error:
                raise SERuleReportInvalidBacklogs(f"Invalid backlog: {item!r}.", "Must be a rule backlog.") from error
        return backlogs

    @property
    def passed(self) -> bool:
        """Tell whether the check found no gap.

        Returns:
            bool: ``True`` when there is no finding and the budget is absent or passed.
        """
        return not self.findings and (self.budget is None or self.budget.passed)

    def findings_of(self, rule_id: str) -> List[RuleFinding]:
        """Return the findings of one rule.

        Args:
            rule_id (str): The rule's id.

        Returns:
            List[RuleFinding]: The findings of that rule, in order.
        """
        return [finding for finding in self.findings if finding.rule_id == rule_id]

    def questions_of(self, rule_id: str) -> List[RuleFinding]:
        """Return the questions of one rule.

        Args:
            rule_id (str): The rule's id.

        Returns:
            List[RuleFinding]: The questions of that rule, in order.
        """
        return [question for question in self.questions if question.rule_id == rule_id]

    def definition_of(self, rule_id: str) -> Optional[RuleDefinition]:
        """Return the definition of one rule.

        Args:
            rule_id (str): The rule's id.

        Returns:
            Optional[RuleDefinition]: The definition whose id is ``rule_id``, ``None`` when there is none.
        """
        for definition in self.definitions:
            if definition.id == rule_id:
                return definition
        return None

    def backlog_of(self, rule_id: str) -> Optional[RuleBacklog]:
        """Return the backlog of one rule.

        Args:
            rule_id (str): The rule's id.

        Returns:
            Optional[RuleBacklog]: The backlog whose rule is ``rule_id``, ``None`` when there is none.
        """
        for backlog in self.backlogs:
            if backlog.rule == rule_id:
                return backlog
        return None
