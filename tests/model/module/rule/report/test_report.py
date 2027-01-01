from __future__ import annotations

# Standard library imports
from typing import Dict, List, Optional, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.rule.budget.file.file import BudgetFile
from hscaffold.model.module.rule.budget.measure.measure import BudgetMeasure
from hscaffold.model.module.rule.definition.definition import RuleDefinition
from hscaffold.model.module.rule.enforcer.enforcer import Enforcer
from hscaffold.model.module.rule.entry.entry import RuleEntry
from hscaffold.model.module.rule.enums import EnforcerKind, FindingKind
from hscaffold.model.module.rule.finding.finding import RuleFinding
from hscaffold.model.module.rule.registry.enforcement.enforcement import RuleEnforcement
from hscaffold.model.module.rule.registry.registry import EnforcementRegistry
from hscaffold.model.module.rule.report.exception import (
    SEInvalidRuleReportException,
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
from hscaffold.model.module.rule.report.report import RuleReport


def an_entry(rule_id: str = "RULE-1") -> RuleEntry:
    return RuleEntry(id=rule_id, title="Tests come first", statement="Write the tests first.")


def a_finding(rule_id: str = "RULE-1", kind: FindingKind = FindingKind.UNENFORCED) -> RuleFinding:
    return RuleFinding(kind=kind, rule_id=rule_id)


def a_question(rule_id: str = "RULE-1") -> RuleFinding:
    return RuleFinding(kind=FindingKind.EXAMPLES_MISSING, rule_id=rule_id)


def a_definition(rule_id: str = "RULE-1") -> RuleDefinition:
    return RuleDefinition.model_validate(
        {
            "id": rule_id,
            "examples": {"broken": "a.py", "clean": "b.py"},
            "enforcers": [{"kind": "pattern", "what": "forbids it", "pattern": "TODO"}],
        }
    )


def a_measure(findings: Optional[List[RuleFinding]] = None) -> BudgetMeasure:
    return BudgetMeasure(
        files=[BudgetFile(path="CLAUDE.md", size_bytes=120)],
        index_path="CLAUDE.md",
        findings=findings if findings else [],
    )


class TestRuleReport:
    def test_defaults(self) -> None:
        report = RuleReport(registry_path="docs/rules/enforcement.json")

        assert report.entries == []
        assert report.page_count == 0
        assert report.registry_path == "docs/rules/enforcement.json"
        assert report.registry == EnforcementRegistry()
        assert report.statement_lines_max == 3
        assert report.findings == []
        assert report.questions == []
        assert report.definitions == []
        assert report.budget is None

    def test_full_valid_construction(self) -> None:
        registry = EnforcementRegistry(
            rules=[
                RuleEnforcement(
                    rule_id="RULE-1", enforcers=[Enforcer(kind=EnforcerKind.TEST, path="tests/a.py", what="checks it")]
                )
            ]
        )
        report = RuleReport(
            entries=[an_entry("RULE-1"), an_entry("RULE-2")],
            page_count=2,
            registry_path="  docs/rules/enforcement.json  ",
            registry=registry,
            statement_lines_max=5,
            findings=[a_finding("RULE-2")],
            questions=[a_question("RULE-1")],
            definitions=[a_definition("RULE-3")],
            budget=a_measure(),
        )

        assert [entry.id for entry in report.entries] == ["RULE-1", "RULE-2"]
        assert report.page_count == 2
        assert report.registry_path == "docs/rules/enforcement.json"
        assert report.registry == registry
        assert report.statement_lines_max == 5
        assert report.findings == [a_finding("RULE-2")]
        assert report.questions == [a_question("RULE-1")]
        assert report.definitions == [a_definition("RULE-3")]
        assert report.budget == a_measure()

    def test_none_becomes_the_default(self) -> None:
        report = RuleReport.model_validate(
            {
                "entries": None,
                "page_count": None,
                "registry_path": "r.json",
                "registry": None,
                "statement_lines_max": None,
                "findings": None,
                "questions": None,
                "definitions": None,
                "budget": None,
            }
        )

        assert report.entries == []
        assert report.page_count == 0
        assert report.registry == EnforcementRegistry()
        assert report.statement_lines_max == 3
        assert report.findings == []
        assert report.questions == []
        assert report.definitions == []
        assert report.budget is None

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("entries", "RULE-1", SERuleReportInvalidEntries),
            ("entries", 5, SERuleReportInvalidEntries),
            ("entries", [5], SERuleReportInvalidEntries),
            ("entries", [{"id": "bad"}], SERuleReportInvalidEntries),
            ("page_count", True, SERuleReportInvalidPageCount),
            ("page_count", -1, SERuleReportInvalidPageCount),
            ("page_count", "2", SERuleReportInvalidPageCount),
            ("page_count", 1.5, SERuleReportInvalidPageCount),
            ("registry_path", None, SERuleReportInvalidRegistryPath),
            ("registry_path", "", SERuleReportInvalidRegistryPath),
            ("registry_path", "   ", SERuleReportInvalidRegistryPath),
            ("registry_path", 5, SERuleReportInvalidRegistryPath),
            ("registry_path", True, SERuleReportInvalidRegistryPath),
            ("registry", 5, SERuleReportInvalidRegistry),
            ("registry", "RULE-1", SERuleReportInvalidRegistry),
            ("registry", ["RULE-1"], SERuleReportInvalidRegistry),
            ("statement_lines_max", True, SERuleReportInvalidStatementLinesMax),
            ("statement_lines_max", 0, SERuleReportInvalidStatementLinesMax),
            ("statement_lines_max", -1, SERuleReportInvalidStatementLinesMax),
            ("statement_lines_max", "3", SERuleReportInvalidStatementLinesMax),
            ("statement_lines_max", 2.5, SERuleReportInvalidStatementLinesMax),
            ("findings", "x", SERuleReportInvalidFindings),
            ("findings", 5, SERuleReportInvalidFindings),
            ("findings", [5], SERuleReportInvalidFindings),
            ("findings", [{"kind": "nope"}], SERuleReportInvalidFindings),
            ("questions", "x", SERuleReportInvalidQuestions),
            ("questions", 5, SERuleReportInvalidQuestions),
            ("questions", [5], SERuleReportInvalidQuestions),
            ("questions", [{"kind": "nope"}], SERuleReportInvalidQuestions),
            ("definitions", "x", SERuleReportInvalidDefinitions),
            ("definitions", 5, SERuleReportInvalidDefinitions),
            ("definitions", [5], SERuleReportInvalidDefinitions),
            ("definitions", [{"id": "bad"}], SERuleReportInvalidDefinitions),
            ("budget", "CLAUDE.md", SERuleReportInvalidBudget),
            ("budget", 5, SERuleReportInvalidBudget),
            ("budget", True, SERuleReportInvalidBudget),
            ("budget", [5], SERuleReportInvalidBudget),
            ("budget", {"index_path": 5}, SERuleReportInvalidBudget),
            ("budget", {}, SERuleReportInvalidBudget),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: Type[Exception]) -> None:
        data: Dict[str, JsonValue] = {"registry_path": "r.json"}
        data[field] = value

        with pytest.raises(exception):
            RuleReport.model_validate(data)

    def test_the_registry_path_is_required(self) -> None:
        with pytest.raises(SERuleReportInvalidRegistryPath):
            RuleReport.model_validate({})

    @pytest.mark.parametrize(
        "exception",
        [
            SERuleReportInvalidBudget,
            SERuleReportInvalidDefinitions,
            SERuleReportInvalidEntries,
            SERuleReportInvalidFindings,
            SERuleReportInvalidPageCount,
            SERuleReportInvalidQuestions,
            SERuleReportInvalidRegistry,
            SERuleReportInvalidRegistryPath,
            SERuleReportInvalidStatementLinesMax,
        ],
    )
    def test_every_field_exception_is_an_invalid_model_exception(self, exception: Type[Exception]) -> None:
        assert issubclass(exception, SEInvalidRuleReportException)
        assert issubclass(SEInvalidRuleReportException, SEInvalidModelException)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            RuleReport.model_validate({"registry_path": "r.json", "colour": "red"})

    def test_the_model_is_frozen(self) -> None:
        report = RuleReport(registry_path="r.json")

        with pytest.raises(ValidationError):
            report.page_count = 3

    def test_round_trip(self) -> None:
        report = RuleReport(
            entries=[an_entry()],
            page_count=1,
            registry_path="r.json",
            registry=EnforcementRegistry(
                rules=[
                    RuleEnforcement(
                        rule_id="RULE-1",
                        enforcers=[Enforcer(kind=EnforcerKind.HOOK, path="hooks/a.py", what="guards it")],
                    )
                ]
            ),
            statement_lines_max=4,
            findings=[RuleFinding(kind=FindingKind.PAGE_MISSING, rule_id="RULE-1", file="docs/a.md", line=3)],
            questions=[a_question()],
            definitions=[a_definition()],
            budget=a_measure(),
        )

        assert RuleReport.model_validate(report.model_dump()) == report
        assert RuleReport.model_validate_json(report.model_dump_json()) == report

    def test_a_report_without_findings_passed(self) -> None:
        assert RuleReport(registry_path="r.json").passed is True

    def test_a_report_with_a_finding_did_not_pass(self) -> None:
        assert RuleReport(registry_path="r.json", findings=[a_finding()]).passed is False

    def test_findings_of_a_rule_keep_their_order(self) -> None:
        first = a_finding("RULE-1", FindingKind.PAGE_MISSING)
        other = a_finding("RULE-2", FindingKind.UNENFORCED)
        second = a_finding("RULE-1", FindingKind.READING_ONLY)
        report = RuleReport(registry_path="r.json", findings=[first, other, second])

        assert report.findings_of("RULE-1") == [first, second]
        assert report.findings_of("RULE-2") == [other]

    def test_findings_of_a_rule_without_findings_is_empty(self) -> None:
        report = RuleReport(registry_path="r.json", findings=[a_finding("RULE-1")])

        assert report.findings_of("RULE-9") == []

    def test_questions_and_definitions_are_read_from_mappings(self) -> None:
        report = RuleReport.model_validate(
            {
                "registry_path": "r.json",
                "questions": [{"kind": "examples-missing", "rule_id": "RULE-1"}],
                "definitions": [a_definition("RULE-2").model_dump()],
            }
        )

        assert report.questions == [a_question("RULE-1")]
        assert report.definitions == [a_definition("RULE-2")]

    def test_questions_of_a_rule_keep_their_order(self) -> None:
        first = a_question("RULE-1")
        other = a_question("RULE-2")
        second = RuleFinding(kind=FindingKind.EXAMPLES_MISSING, rule_id="RULE-1", file="docs/a.md")
        report = RuleReport(registry_path="r.json", questions=[first, other, second])

        assert report.questions_of("RULE-1") == [first, second]
        assert report.questions_of("RULE-2") == [other]

    def test_questions_of_a_rule_without_questions_is_empty(self) -> None:
        report = RuleReport(registry_path="r.json", questions=[a_question("RULE-1")])

        assert report.questions_of("RULE-9") == []

    def test_questions_are_not_findings(self) -> None:
        report = RuleReport(registry_path="r.json", questions=[a_question("RULE-1")])

        assert report.findings_of("RULE-1") == []

    def test_definition_of_a_rule_is_found_by_its_id(self) -> None:
        report = RuleReport(registry_path="r.json", definitions=[a_definition("RULE-1"), a_definition("RULE-2")])

        assert report.definition_of("RULE-2") == a_definition("RULE-2")

    def test_definition_of_an_unknown_rule_is_none(self) -> None:
        report = RuleReport(registry_path="r.json", definitions=[a_definition("RULE-1")])

        assert report.definition_of("RULE-9") is None

    def test_a_report_with_only_questions_passed(self) -> None:
        report = RuleReport(registry_path="r.json", questions=[a_question("RULE-1"), a_question("RULE-2")])

        assert report.passed is True

    def test_a_report_with_questions_and_a_finding_did_not_pass(self) -> None:
        report = RuleReport(registry_path="r.json", questions=[a_question()], findings=[a_finding()])

        assert report.passed is False

    def test_a_budget_is_read_from_a_mapping(self) -> None:
        report = RuleReport.model_validate({"registry_path": "r.json", "budget": {"index_path": "CLAUDE.md"}})

        assert report.budget == BudgetMeasure(index_path="CLAUDE.md")

    def test_a_report_with_a_passing_budget_passed(self) -> None:
        assert RuleReport(registry_path="r.json", budget=a_measure()).passed is True

    def test_a_report_with_a_budget_finding_did_not_pass(self) -> None:
        exceeded = a_finding("RULE-1", FindingKind.BUDGET_SESSION_EXCEEDED)
        report = RuleReport(registry_path="r.json", budget=a_measure([exceeded]))

        assert report.findings == []
        assert report.passed is False

    def test_a_report_without_a_budget_passes_as_before(self) -> None:
        assert RuleReport(registry_path="r.json", budget=None).passed is True
