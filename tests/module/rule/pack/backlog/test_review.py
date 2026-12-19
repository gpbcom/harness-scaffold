from __future__ import annotations

from asyncio import run
from pathlib import Path
from typing import List

import pytest

from hscaffold.model.module.rule.enums import FindingKind, RuleSeverity
from hscaffold.model.module.rule.report.report import RuleReport
from hscaffold.module.rule.pack.backlog.backlog import RuleBacklogFile
from tests.module.rule.pack.backlog.helpers import (
    FORBIDDEN,
    RULE_ID,
    UNRUNNABLE,
    a_config,
    a_definition,
    a_report,
    backlog_of,
    write,
    write_backlog,
)


class TestReview:
    COUNT = 14

    def _names(self) -> List[str]:
        return [f"src/file{number:02d}.txt" for number in range(1, self.COUNT + 1)]

    def _breaking(self, root: Path, names: List[str]) -> None:
        for name in names:
            write(root, name, f"a {FORBIDDEN} word\n")

    def _review(self, root: Path, report: RuleReport) -> RuleReport:
        return run(RuleBacklogFile(root).review(a_config(), report))

    def test_a_fixed_file_leaves_the_backlog_of_a_warning_rule_without_a_finding(self, tmp_path: Path) -> None:
        config = a_config()
        names = self._names()
        self._breaking(tmp_path, names[:-1])
        write(tmp_path, names[-1], "all good\n")
        write_backlog(tmp_path, config, names)
        result = self._review(tmp_path, a_report(a_definition()))
        left = names[:-1]
        stored = backlog_of(tmp_path, config)
        assert stored is not None
        assert stored.files == left
        assert len(left) == self.COUNT - 1
        assert [backlog.files for backlog in result.backlogs] == [left]
        assert result.findings == []

    def test_a_fixed_file_that_breaks_again_is_a_broken_rule(self, tmp_path: Path) -> None:
        config = a_config()
        names = self._names()
        self._breaking(tmp_path, names)
        write_backlog(tmp_path, config, names[:-1])
        result = self._review(tmp_path, a_report(a_definition()))
        assert [(item.kind, item.rule_id, item.subject, item.file) for item in result.findings] == [
            (FindingKind.RULE_BROKEN, RULE_ID, names[-1], names[-1])
        ]

    def test_a_new_file_that_breaks_is_a_broken_rule_and_stays_out_of_the_backlog(self, tmp_path: Path) -> None:
        config = a_config()
        self._breaking(tmp_path, ["src/old.txt", "src/new.txt"])
        write_backlog(tmp_path, config, ["src/old.txt"])
        result = self._review(tmp_path, a_report(a_definition()))
        assert [(item.kind, item.file) for item in result.findings] == [(FindingKind.RULE_BROKEN, "src/new.txt")]
        stored = backlog_of(tmp_path, config)
        assert stored is not None
        assert stored.files == ["src/old.txt"]

    def test_a_broken_rule_is_reported_whatever_the_severity(self, tmp_path: Path) -> None:
        config = a_config()
        self._breaking(tmp_path, ["src/new.txt"])
        write_backlog(tmp_path, config, [])
        result = self._review(tmp_path, a_report(a_definition(severity=RuleSeverity.ERROR)))
        assert [item.kind for item in result.findings] == [FindingKind.RULE_BROKEN]

    def test_an_error_rule_has_one_open_backlog_finding_per_file_left(self, tmp_path: Path) -> None:
        config = a_config()
        names = self._names()[:5]
        self._breaking(tmp_path, names[:-1])
        write(tmp_path, names[-1], "all good\n")
        write_backlog(tmp_path, config, names)
        result = self._review(tmp_path, a_report(a_definition(severity=RuleSeverity.ERROR)))
        assert [(item.kind, item.rule_id, item.subject, item.file) for item in result.findings] == [
            (FindingKind.BACKLOG_OPEN, RULE_ID, name, name) for name in names[:-1]
        ]

    def test_an_empty_backlog_and_no_break_gives_no_finding(self, tmp_path: Path) -> None:
        config = a_config()
        write(tmp_path, "src/clean.txt", "all good\n")
        write_backlog(tmp_path, config, [])
        result = self._review(tmp_path, a_report(a_definition(severity=RuleSeverity.ERROR)))
        assert result.findings == []

    def test_a_rule_with_no_backlog_file_is_never_run_and_the_report_comes_back_equal(self, tmp_path: Path) -> None:
        write(tmp_path, "src/file.txt", "text\n")
        report = a_report(a_definition(command=UNRUNNABLE))
        assert self._review(tmp_path, report) == report

    def test_a_retired_rule_is_left_alone(self, tmp_path: Path) -> None:
        config = a_config()
        write(tmp_path, "src/fixed.txt", "all good\n")
        path = write_backlog(tmp_path, config, ["src/fixed.txt"])
        before = path.read_bytes()
        report = a_report(a_definition(command=UNRUNNABLE), retired=True)
        assert self._review(tmp_path, report) == report
        assert path.read_bytes() == before

    def test_a_command_that_cannot_start_is_reported_and_leaves_the_backlog_as_it_was(self, tmp_path: Path) -> None:
        config = a_config()
        write(tmp_path, "src/fixed.txt", "all good\n")
        path = write_backlog(tmp_path, config, ["src/fixed.txt", "src/gone.txt"])
        before = path.read_bytes()
        result = self._review(tmp_path, a_report(a_definition(command=UNRUNNABLE)))
        assert [(item.kind, item.rule_id, item.subject) for item in result.findings] == [
            (FindingKind.ENFORCER_UNRUNNABLE, RULE_ID, "SERuleEnforcerRunError")
        ]
        assert path.read_bytes() == before

    @pytest.mark.parametrize("severity", [RuleSeverity.WARNING, RuleSeverity.ERROR])
    def test_a_second_review_changes_no_byte(self, tmp_path: Path, severity: RuleSeverity) -> None:
        config = a_config()
        names = self._names()
        self._breaking(tmp_path, names[:-1])
        write(tmp_path, names[-1], "all good\n")
        path = write_backlog(tmp_path, config, names)
        report = a_report(a_definition(severity=severity))
        self._review(tmp_path, report)
        first = {item: item.read_bytes() for item in tmp_path.rglob("*") if item.is_file()}
        self._review(tmp_path, report)
        second = {item: item.read_bytes() for item in tmp_path.rglob("*") if item.is_file()}
        assert second == first
        assert path in second
