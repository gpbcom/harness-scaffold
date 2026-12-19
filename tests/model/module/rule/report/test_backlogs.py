from __future__ import annotations

# Standard library imports
from typing import Dict, List, Optional

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.model.module.rule.enums import FindingKind
from hscaffold.model.module.rule.finding.finding import RuleFinding
from hscaffold.model.module.rule.pack.backlog.backlog import RuleBacklog
from hscaffold.model.module.rule.report.exception import SERuleReportInvalidBacklogs
from hscaffold.model.module.rule.report.report import RuleReport


def a_backlog(rule: str = "RULE-1", files: Optional[List[str]] = None) -> RuleBacklog:
    return RuleBacklog(rule=rule, files=files if files else ["src/a.py"])


class TestBacklogs:
    def test_backlogs_are_empty_by_default(self) -> None:
        assert RuleReport(registry_path="r.json").backlogs == []

    def test_none_becomes_an_empty_list(self) -> None:
        report = RuleReport.model_validate({"registry_path": "r.json", "backlogs": None})

        assert report.backlogs == []

    def test_backlog_objects_are_accepted(self) -> None:
        report = RuleReport(registry_path="r.json", backlogs=[a_backlog("RULE-1"), a_backlog("RULE-2")])

        assert [backlog.rule for backlog in report.backlogs] == ["RULE-1", "RULE-2"]

    def test_backlog_mappings_are_accepted(self) -> None:
        report = RuleReport.model_validate(
            {"registry_path": "r.json", "backlogs": [{"rule": "RULE-1", "files": ["src/a.py"]}]}
        )

        assert report.backlogs == [a_backlog("RULE-1", ["src/a.py"])]

    @pytest.mark.parametrize(
        "value",
        ["RULE-1", 5, True, [5], ["RULE-1"], [{"files": ["a.py"]}], [{"rule": "bad id", "files": "x"}]],
    )
    def test_rejects_bad_values(self, value: JsonValue) -> None:
        data: Dict[str, JsonValue] = {"registry_path": "r.json", "backlogs": value}

        with pytest.raises(SERuleReportInvalidBacklogs):
            RuleReport.model_validate(data)

    def test_the_round_trip_keeps_the_backlogs(self) -> None:
        report = RuleReport(registry_path="r.json", backlogs=[a_backlog("RULE-1", ["a.py", "b.py"])])

        assert RuleReport.model_validate(report.model_dump()) == report
        assert RuleReport.model_validate_json(report.model_dump_json()) == report

    def test_the_backlog_of_a_rule_is_found_by_its_id(self) -> None:
        report = RuleReport(registry_path="r.json", backlogs=[a_backlog("RULE-1"), a_backlog("RULE-2", ["b.py"])])

        assert report.backlog_of("RULE-2") == a_backlog("RULE-2", ["b.py"])

    def test_the_backlog_of_an_unknown_rule_is_none(self) -> None:
        report = RuleReport(registry_path="r.json", backlogs=[a_backlog("RULE-1")])

        assert report.backlog_of("RULE-9") is None

    def test_a_report_with_a_backlog_and_no_finding_passed(self) -> None:
        assert RuleReport(registry_path="r.json", backlogs=[a_backlog()]).passed is True

    def test_a_report_with_a_backlog_and_a_finding_did_not_pass(self) -> None:
        finding = RuleFinding(kind=FindingKind.UNENFORCED, rule_id="RULE-1")

        assert RuleReport(registry_path="r.json", backlogs=[a_backlog()], findings=[finding]).passed is False
