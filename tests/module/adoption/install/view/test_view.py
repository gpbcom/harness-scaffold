from __future__ import annotations

import io
import re
from datetime import UTC, datetime, timedelta
from typing import List, Optional, Tuple

import pytest

from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.mode.mode import ModeProbe
from hscaffold.model.core.entry.count.count import CountEntry
from hscaffold.model.module.adoption.report.backup.backup import ReportBackup
from hscaffold.model.module.adoption.report.count.count import ReportCount
from hscaffold.model.module.adoption.report.doctor.doctor import ReportDoctor
from hscaffold.model.module.adoption.report.enums import ReportOutcome
from hscaffold.model.module.adoption.report.report import AdoptionReport
from hscaffold.model.module.adoption.report.scan.scan import ReportScan
from hscaffold.model.module.adoption.rule.enums import ExtractedRuleOrigin, ExtractedRuleStatus
from hscaffold.model.module.adoption.rule.rule import ExtractedRule
from hscaffold.model.module.adoption.rule.source.enums import RuleSourceKind
from hscaffold.model.module.adoption.rule.source.source import RuleSource
from hscaffold.model.module.adoption.scan.enums import GapKind, ScanPart
from hscaffold.model.module.adoption.scan.gap.gap import ScanGap
from hscaffold.model.module.lifecycle.own.clash.clash import NameClash
from hscaffold.model.module.lifecycle.own.clash.enums import ClashChoice
from hscaffold.module.adoption.install.view.view import InstallView


class TestInstallView:
    BACKUP_FOLDER = ".hscaffold/adoption/backups/2026-12-03T10-15-02Z"
    REPORT_PATH = ".hscaffold/adoption/report.md"
    FAILURE = ".github/workflows/ci.yml: permission denied."
    REPLACED = ("CLAUDE.md", ".github/workflows/ci.yml", ".pre-commit-config.yaml")
    TEAM_FILES = (".claude/hooks/lint.py", ".claude/skills/deploy/SKILL.md")
    HIDDEN = "hscaffold board"
    STATEMENTS = ("Every class has a docstring.", "Services are one class.", "Imports are sorted.")

    def _view(self) -> Tuple[InstallView, io.StringIO]:
        out = io.StringIO()
        probe = ModeProbe(environment={}, stdout=out, stdin=io.StringIO())
        return InstallView(TerminalConsole(probe)), out

    def _rule(self, number: int) -> ExtractedRule:
        return ExtractedRule(
            id=f"AR-0{number}",
            statement=self.STATEMENTS[number - 1],
            origin=ExtractedRuleOrigin.INSTRUCTION,
            status=ExtractedRuleStatus.CONFIRMED,
            sources=[
                RuleSource(kind=RuleSourceKind.AI_INSTRUCTION, path="CLAUDE.md", line_start=number, read_by="claude")
            ],
        )

    def _report(
        self,
        outcome: ReportOutcome = ReportOutcome.INSTALLED,
        confirmed: bool = True,
        unenforced: bool = True,
        front_ends: Optional[List[str]] = None,
        seconds: int = 161,
    ) -> AdoptionReport:
        started_at = datetime(2026, 12, 3, 10, 15, 2, tzinfo=UTC)
        rules = [self._rule(number) for number in (1, 2, 3)] if confirmed else []
        failed = outcome == ReportOutcome.FAILED
        doctor: Optional[ReportDoctor] = ReportDoctor(passed=True)
        if outcome == ReportOutcome.PARTIAL:
            doctor = ReportDoctor(passed=False, problems=2, failing=["hooks: install the hook.", "host: sign in."])
        elif failed:
            doctor = None
        return AdoptionReport(
            run_id="2026-12-03T10-15-02Z",
            started_at=started_at,
            finished_at=started_at + timedelta(seconds=seconds),
            project_root="/work/acme-api",
            tool_version="1.0.0",
            outcome=outcome,
            scan=ReportScan(languages=["python"], front_ends=["web"] if front_ends is None else front_ends),
            rules=rules,
            counts=ReportCount(
                by_status=[CountEntry(key="confirmed", count=len(rules))],
                by_origin=[CountEntry(key="instruction", count=len(rules))],
            ),
            unenforced=[rule.id for rule in rules] if unenforced else [],
            not_read=[
                ScanGap(
                    kind=GapKind.NOT_READ,
                    part=ScanPart.CI,
                    subject="legacy/lint.cfg",
                    reason="No reader for this tool.",
                )
            ],
            backups=[
                ReportBackup(original=path, backup=f"{self.BACKUP_FOLDER}/{path}", sha256="0a1b2c3d" * 8)
                for path in self.REPLACED
            ],
            installed=[".claude/rules/tickets.md", "harness.yaml"],
            doctor=doctor,
            failure=self.FAILURE if failed else None,
        )

    def _output(self, report: AdoptionReport) -> str:
        view, out = self._view()
        view.display(report)
        return out.getvalue()

    def test_the_lines_are_those_of_the_screen(self) -> None:
        assert InstallView.DONE_LINE == "Adoption finished in {duration}. Doctor: {doctor}."
        assert InstallView.EMPTY_LINE == (
            "No rule was adopted. The harness was installed with the rules of its language packs."
        )
        assert InstallView.PARTIAL_LINE == ("Doctor: {count} checks failed. The installation was kept. See the report.")
        assert InstallView.ERROR_LINE == "Installation failed: {failure}"
        assert InstallView.RESTORED_LINE == "All {count} replaced files were restored from their backups."
        assert InstallView.UNCHANGED_LINE == "Nothing to change. The project is already adopted."

    def test_the_labels_and_steps_are_those_of_the_screen(self) -> None:
        assert (
            InstallView.RULES_LABEL,
            InstallView.SOURCE_LABEL,
            InstallView.UNENFORCED_LABEL,
            InstallView.BACKUPS_LABEL,
            InstallView.INSTALLED_LABEL,
            InstallView.NOT_READ_LABEL,
            InstallView.REPORT_LABEL,
        ) == ("Rules", "By source", "Unenforced", "Backups", "Installed", "Not read", "Report")
        assert InstallView.NEXT_STEPS_TITLE == "Next steps"
        assert InstallView.COMMIT_STEP == "Review the changes and commit them."
        assert InstallView.ENFORCER_STEP == "Add an enforcer to the {count} unenforced rules: hscaffold rule check"
        assert InstallView.SPEC_STEP == "Specify the existing code: hscaffold spec retro"
        assert InstallView.GUI_STEP == "This project has a GUI: map its screens (F10, UC-F10-06)."
        assert InstallView.UNENFORCED_SHOWN_MAX == 2

    def test_the_rows_follow_the_mock_up_with_the_report_path_last(self) -> None:
        view, _ = self._view()
        rows = view.rows(self._report())
        assert [label for label, _ in rows if label] == [
            "Rules",
            "By source",
            "Unenforced",
            "Backups",
            "Installed",
            "Not read",
            "Report",
        ]
        assert rows[-1] == ("Report", self.REPORT_PATH)

    def test_the_done_screen_gives_the_duration_and_the_doctor(self) -> None:
        text = self._output(self._report())
        assert "Adoption finished in 2 min 41 s. Doctor: passed." in text
        assert InstallView.EMPTY_LINE not in text

    def test_a_duration_under_a_minute_has_only_seconds(self) -> None:
        text = self._output(self._report(seconds=12))
        assert "Adoption finished in 12 s. Doctor: passed." in text

    @pytest.mark.parametrize(
        "expected",
        [
            "Rules",
            "3 found",
            "By source",
            "Unenforced",
            "AR-01",
            "AR-02",
            "1 more",
            "Backups",
            BACKUP_FOLDER,
            "CLAUDE.md",
            ".github/workflows/ci.yml",
            ".pre-commit-config.yaml",
            "Installed",
            "2 managed files",
            "Not read",
            "legacy/lint.cfg",
            "No reader for this tool.",
            "Report",
            REPORT_PATH,
        ],
    )
    def test_the_done_screen_holds_each_row(self, expected: str) -> None:
        assert expected in self._output(self._report())

    def test_only_two_unenforced_rules_are_shown(self) -> None:
        text = self._output(self._report())
        assert self.STATEMENTS[0] in text
        assert self.STATEMENTS[1] in text
        assert self.STATEMENTS[2] not in text

    def test_the_done_screen_numbers_the_next_steps(self) -> None:
        view, out = self._view()
        report = self._report()
        view.display(report)
        text = out.getvalue()
        assert InstallView.NEXT_STEPS_TITLE in text
        for number, step in enumerate(view.next_steps(report), start=1):
            assert f"{number}. {step}" in text

    @pytest.mark.parametrize(
        ("unenforced", "front_ends", "expected"),
        [
            (True, ["web"], ["commit", "enforcer", "spec", "gui"]),
            (False, ["web"], ["commit", "spec", "gui"]),
            (True, [], ["commit", "enforcer", "spec"]),
            (False, [], ["commit", "spec"]),
        ],
    )
    def test_the_next_steps_depend_on_the_report(
        self, unenforced: bool, front_ends: List[str], expected: List[str]
    ) -> None:
        steps = {
            "commit": InstallView.COMMIT_STEP,
            "enforcer": InstallView.ENFORCER_STEP.format(count=3),
            "spec": InstallView.SPEC_STEP,
            "gui": InstallView.GUI_STEP,
        }
        view, _ = self._view()
        report = self._report(unenforced=unenforced, front_ends=front_ends)
        assert view.next_steps(report) == [steps[name] for name in expected]

    def test_the_empty_state_says_no_rule_was_adopted(self) -> None:
        text = self._output(self._report(confirmed=False))
        assert InstallView.EMPTY_LINE in text
        assert "Adoption finished in 2 min 41 s. Doctor: passed." in text
        assert InstallView.COMMIT_STEP in text

    def test_the_partial_state_counts_the_failing_checks(self) -> None:
        text = self._output(self._report(ReportOutcome.PARTIAL))
        assert InstallView.PARTIAL_LINE.format(count=2) in text
        assert self.REPORT_PATH in text
        assert f"1. {InstallView.COMMIT_STEP}" in text

    def test_the_error_state_gives_the_failure_and_what_was_restored(self) -> None:
        text = self._output(self._report(ReportOutcome.FAILED))
        assert InstallView.ERROR_LINE.format(failure=self.FAILURE) in text
        assert InstallView.RESTORED_LINE.format(count=3) in text
        assert InstallView.NEXT_STEPS_TITLE not in text

    def test_the_unchanged_state_says_so_alone(self) -> None:
        text = self._output(self._report(ReportOutcome.UNCHANGED))
        assert InstallView.UNCHANGED_LINE in text
        assert InstallView.NEXT_STEPS_TITLE not in text
        assert self.REPORT_PATH not in text

    def test_show_unchanged_writes_one_line(self) -> None:
        view, out = self._view()
        view.show_unchanged()
        lines = [line for line in out.getvalue().splitlines() if line.strip()]
        assert len(lines) == 1
        assert InstallView.UNCHANGED_LINE in lines[0]

    @pytest.mark.parametrize("outcome", list(ReportOutcome))
    def test_the_plain_output_holds_no_colour_code(
        self, outcome: ReportOutcome, capsys: pytest.CaptureFixture[str]
    ) -> None:
        text = self._output(self._report(outcome))
        assert text.strip()
        assert "\x1b" not in text
        assert "\r" not in text
        assert capsys.readouterr().out == ""

    def _clash(self, name: str, choice: ClashChoice, hidden_command: Optional[str] = None) -> NameClash:
        return NameClash(
            path=f".claude/skills/{name}/SKILL.md",
            renamed_to=f".claude/skills/{name}-team/SKILL.md",
            choice=choice,
            hidden_command=hidden_command,
        )

    def test_the_team_owned_files_are_counted(self) -> None:
        report = self._report().model_copy(update={"team_owned": list(self.TEAM_FILES)})
        text = self._output(report)
        assert re.search(r"^Team-owned\s+2 files kept, listed in the manifest$", text, re.MULTILINE)

    def test_each_clash_has_its_line_with_its_choice(self) -> None:
        clashes = [
            self._clash("board", ClashChoice.RENAME),
            self._clash("plan", ClashChoice.OVERRIDE, self.HIDDEN),
            self._clash("ship", ClashChoice.REPLACE),
        ]
        text = self._output(self._report().model_copy(update={"clashes": clashes}))
        assert re.search(r"^Clashes\b", text, re.MULTILINE)
        lines = {}
        for clash in clashes:
            found = [line for line in text.splitlines() if clash.path in line]
            assert len(found) == 1
            lines[clash.choice] = found[0]
            assert clash.choice.value in found[0]
        assert clashes[0].renamed_to in lines[ClashChoice.RENAME]
        assert self.HIDDEN in lines[ClashChoice.OVERRIDE]
        assert clashes[1].renamed_to not in text
        assert clashes[2].renamed_to not in text

    def test_no_team_file_and_no_clash_print_neither(self) -> None:
        text = self._output(self._report())
        assert "Team-owned" not in text
        assert "Clashes" not in text
