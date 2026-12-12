from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.exceptions import SEInvalidModelException
from hscaffold.models.rules.enforcers.enforcer import Enforcer
from hscaffold.models.rules.entries.entry import RuleEntry
from hscaffold.models.rules.enums import EnforcerKind, FindingKind
from hscaffold.models.rules.findings.finding import RuleFinding
from hscaffold.models.rules.registries.registry import EnforcementRegistry
from hscaffold.models.rules.reports.exceptions import (
    SEInvalidRuleReportException,
    SERuleReportInvalidEntries,
    SERuleReportInvalidFindings,
    SERuleReportInvalidPageCount,
    SERuleReportInvalidRegistry,
    SERuleReportInvalidRegistryPath,
    SERuleReportInvalidStatementLinesMax,
)
from hscaffold.models.rules.reports.report import RuleReport


def an_entry(rule_id: str = "RULE-1") -> RuleEntry:
    return RuleEntry(id=rule_id, title="Tests come first", statement="Write the tests first.")


def a_finding(rule_id: str = "RULE-1", kind: FindingKind = FindingKind.UNENFORCED) -> RuleFinding:
    return RuleFinding(kind=kind, rule_id=rule_id)


class TestRuleReport:
    def test_defaults(self) -> None:
        report = RuleReport(registry_path="docs/rules/enforcement.json")

        assert report.entries == []
        assert report.page_count == 0
        assert report.registry_path == "docs/rules/enforcement.json"
        assert report.registry == EnforcementRegistry()
        assert report.statement_lines_max == 3
        assert report.findings == []

    def test_full_valid_construction(self) -> None:
        registry = EnforcementRegistry(
            rules={"RULE-1": [Enforcer(kind=EnforcerKind.TEST, path="tests/a.py", what="checks it")]}
        )
        report = RuleReport(
            entries=[an_entry("RULE-1"), an_entry("RULE-2")],
            page_count=2,
            registry_path="  docs/rules/enforcement.json  ",
            registry=registry,
            statement_lines_max=5,
            findings=[a_finding("RULE-2")],
        )

        assert [entry.id for entry in report.entries] == ["RULE-1", "RULE-2"]
        assert report.page_count == 2
        assert report.registry_path == "docs/rules/enforcement.json"
        assert report.registry == registry
        assert report.statement_lines_max == 5
        assert report.findings == [a_finding("RULE-2")]

    def test_none_becomes_the_default(self) -> None:
        report = RuleReport.model_validate(
            {
                "entries": None,
                "page_count": None,
                "registry_path": "r.json",
                "registry": None,
                "statement_lines_max": None,
                "findings": None,
            }
        )

        assert report.entries == []
        assert report.page_count == 0
        assert report.registry == EnforcementRegistry()
        assert report.statement_lines_max == 3
        assert report.findings == []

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
            SERuleReportInvalidEntries,
            SERuleReportInvalidFindings,
            SERuleReportInvalidPageCount,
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
                rules={"RULE-1": [Enforcer(kind=EnforcerKind.HOOK, path="hooks/a.py", what="guards it")]}
            ),
            statement_lines_max=4,
            findings=[RuleFinding(kind=FindingKind.PAGE_MISSING, rule_id="RULE-1", file="docs/a.md", line=3)],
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
