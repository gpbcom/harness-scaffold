from __future__ import annotations

import json
import re
from datetime import UTC, datetime
from pathlib import Path
from typing import List, Optional

import pytest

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
from hscaffold.module.adoption.install.exception import SEInstallReportError
from hscaffold.module.adoption.install.report.report import AdoptionReportFile


class TestAdoptionReportFile:
    MARKDOWN_PATH = ".hscaffold/adoption/report.md"
    JSON_PATH = ".hscaffold/adoption/report.json"
    BACKUP_PATH = ".hscaffold/adoption/backups/2026-12-03T10-15-02Z/.github/workflows/ci.yml"
    SECRET = "ghp_abc123def456"
    TEAM_FILES = (".claude/hooks/lint.py", ".claude/skills/deploy/SKILL.md")
    CLASH_PATH = ".claude/skills/board/SKILL.md"
    RENAMED_PATH = ".claude/skills/board-team/SKILL.md"
    HIDDEN = "hscaffold board"

    def _rule(
        self, identifier: str, statement: str, status: ExtractedRuleStatus, path: str, line: int
    ) -> ExtractedRule:
        return ExtractedRule(
            id=identifier,
            statement=statement,
            origin=ExtractedRuleOrigin.INSTRUCTION,
            status=status,
            sources=[RuleSource(kind=RuleSourceKind.AI_INSTRUCTION, path=path, line_start=line, read_by="claude")],
        )

    def _report(self) -> AdoptionReport:
        rules = [
            self._rule("AR-01", "Every class has a docstring.", ExtractedRuleStatus.CONFIRMED, "CLAUDE.md", 42),
            self._rule("AR-02", "Lines are short.", ExtractedRuleStatus.REJECTED, "docs/style.md", 7),
        ]
        return AdoptionReport(
            run_id="2026-12-03T10-15-02Z",
            started_at=datetime(2026, 12, 3, 10, 15, 2, tzinfo=UTC),
            finished_at=datetime(2026, 12, 3, 10, 17, 43, tzinfo=UTC),
            project_root="/work/acme-api",
            tool_version="1.0.0",
            outcome=ReportOutcome.PARTIAL,
            scan=ReportScan(languages=["python"], front_ends=["web"]),
            rules=rules,
            counts=ReportCount(
                by_status=[CountEntry(key="confirmed", count=1), CountEntry(key="rejected", count=1)],
                by_origin=[CountEntry(key="instruction", count=2)],
            ),
            unenforced=["AR-01"],
            not_read=[
                ScanGap(
                    kind=GapKind.NOT_READ,
                    part=ScanPart.CI,
                    subject="legacy/lint.cfg",
                    reason="No reader for this tool.",
                )
            ],
            backups=[ReportBackup(original=".github/workflows/ci.yml", backup=self.BACKUP_PATH, sha256="0a1b2c3d" * 8)],
            installed=[".claude/rules/tickets.md", "harness.yaml"],
            doctor=ReportDoctor(passed=False, problems=1, failing=["hooks: install the hook."]),
        )

    def _tampered(self, field: str) -> AdoptionReport:
        report = self._report()
        values = {name: getattr(report, name) for name in AdoptionReport.model_fields}
        if field == "installed":
            values[field] = [self.SECRET]
        elif field == "not_read":
            values[field] = [
                ScanGap.model_construct(
                    kind=GapKind.NOT_READ, part=ScanPart.CI, subject="lint.cfg", reason=f"Token {self.SECRET}"
                )
            ]
        else:
            values[field] = ReportDoctor.model_construct(
                passed=False, problems=1, warnings=0, failing=[f"host: {self.SECRET}"]
            )
        return AdoptionReport.model_construct(**values)

    def _clash_line(self, tmp_path: Path, choice: ClashChoice, hidden_command: Optional[str]) -> str:
        clash = NameClash(
            path=self.CLASH_PATH, renamed_to=self.RENAMED_PATH, choice=choice, hidden_command=hidden_command
        )
        AdoptionReportFile(tmp_path).write(self._report().model_copy(update={"clashes": [clash]}))
        section = self._section((tmp_path / self.MARKDOWN_PATH).read_text(encoding="utf-8"), "Clashes")
        lines = [line for line in section.splitlines() if self.CLASH_PATH in line]
        assert len(lines) == 1
        return lines[0]

    def _section(self, markdown: str, title: str) -> str:
        match = re.search(rf"^#+ {title}\b.*?$(.*?)(?=^#+ |\Z)", markdown, re.MULTILINE | re.DOTALL)
        assert match, f"no section {title}"
        return match.group(1)

    def test_the_files_live_under_the_adoption_folder(self) -> None:
        assert AdoptionReportFile.FOLDER == ".hscaffold/adoption"
        assert AdoptionReportFile.MARKDOWN_NAME == "report.md"
        assert AdoptionReportFile.JSON_NAME == "report.json"

    def test_write_puts_both_files_and_returns_their_posix_paths(self, tmp_path: Path) -> None:
        written = AdoptionReportFile(tmp_path).write(self._report())
        assert written == [self.MARKDOWN_PATH, self.JSON_PATH]
        assert (tmp_path / self.MARKDOWN_PATH).is_file()
        assert (tmp_path / self.JSON_PATH).is_file()

    def test_write_keeps_the_texts_of_markdown_and_json_with_line_feeds(self, tmp_path: Path) -> None:
        file = AdoptionReportFile(tmp_path)
        report = self._report()
        file.write(report)
        assert (tmp_path / self.MARKDOWN_PATH).read_bytes() == file.markdown(report).encode("utf-8")
        assert (tmp_path / self.JSON_PATH).read_bytes() == file.json(report).encode("utf-8")
        assert b"\r" not in (tmp_path / self.MARKDOWN_PATH).read_bytes()

    def test_the_json_is_the_model_dump_with_a_final_newline(self, tmp_path: Path) -> None:
        report = self._report()
        text = AdoptionReportFile(tmp_path).json(report)
        assert text == report.model_dump_json(by_alias=True, indent=2) + "\n"

    def test_the_json_has_kebab_keys(self, tmp_path: Path) -> None:
        AdoptionReportFile(tmp_path).write(self._report())
        data = json.loads((tmp_path / self.JSON_PATH).read_text(encoding="utf-8"))
        assert {"run-id", "started-at", "finished-at", "project-root", "tool-version", "not-read"} <= set(data)
        assert not [key for key in data if "_" in key]
        assert data["counts"]["by-status"] == {"confirmed": 1, "rejected": 1}

    def test_read_gives_the_written_report_back(self, tmp_path: Path) -> None:
        file = AdoptionReportFile(tmp_path)
        report = self._report()
        file.write(report)
        assert file.read() == report

    def test_read_gives_none_with_no_file(self, tmp_path: Path) -> None:
        assert AdoptionReportFile(tmp_path).read() is None

    @pytest.mark.parametrize("text", ["not json", "{}", '{"run-id": "yesterday"}'])
    def test_read_refuses_a_file_that_is_no_report(self, tmp_path: Path, text: str) -> None:
        (tmp_path / ".hscaffold" / "adoption").mkdir(parents=True)
        (tmp_path / self.JSON_PATH).write_text(text, encoding="utf-8")
        with pytest.raises(SEInstallReportError):
            AdoptionReportFile(tmp_path).read()

    def test_write_refuses_a_folder_it_cannot_create(self, tmp_path: Path) -> None:
        (tmp_path / ".hscaffold").write_text("a file", encoding="utf-8")
        with pytest.raises(SEInstallReportError) as raised:
            AdoptionReportFile(tmp_path).write(self._report())
        assert isinstance(raised.value.__cause__, OSError)

    @pytest.mark.parametrize("field", ["installed", "not_read", "doctor"])
    def test_a_report_holding_a_secret_is_refused_and_writes_neither_file(self, tmp_path: Path, field: str) -> None:
        with pytest.raises(SEInstallReportError):
            AdoptionReportFile(tmp_path).write(self._tampered(field))
        assert not (tmp_path / self.MARKDOWN_PATH).exists()
        assert not (tmp_path / self.JSON_PATH).exists()

    def test_the_markdown_has_its_sections_in_order(self, tmp_path: Path) -> None:
        markdown = AdoptionReportFile(tmp_path).markdown(self._report())
        titles: List[str] = ["Rules", "By source", "Unenforced", "Backups", "Installed", "Not read", "Doctor"]
        positions = []
        for title in titles:
            match = re.search(rf"^#+ {title}\b", markdown, re.MULTILINE)
            assert match, f"no section {title}"
            positions.append(match.start())
        assert positions == sorted(positions)
        assert ReportOutcome.PARTIAL.value in markdown[: positions[0]].lower()

    def test_the_markdown_lists_the_rules_with_status_and_sources(self, tmp_path: Path) -> None:
        rules = self._section(AdoptionReportFile(tmp_path).markdown(self._report()), "Rules")
        for expected in (
            "AR-01",
            "Every class has a docstring.",
            "confirmed",
            "CLAUDE.md:42",
            "AR-02",
            "rejected",
            "docs/style.md:7",
        ):
            assert expected in rules

    @pytest.mark.parametrize(
        ("title", "expected"),
        [
            ("By source", "instruction"),
            ("Unenforced", "AR-01"),
            ("Backups", ".github/workflows/ci.yml"),
            ("Backups", BACKUP_PATH),
            ("Installed", ".claude/rules/tickets.md"),
            ("Installed", "harness.yaml"),
            ("Not read", "legacy/lint.cfg"),
            ("Not read", "No reader for this tool."),
            ("Doctor", "hooks: install the hook."),
        ],
    )
    def test_the_markdown_lists_what_the_adoption_did(self, tmp_path: Path, title: str, expected: str) -> None:
        markdown = AdoptionReportFile(tmp_path).markdown(self._report())
        assert expected in self._section(markdown, title)

    def test_the_paths_use_forward_slashes(self, tmp_path: Path) -> None:
        file = AdoptionReportFile(tmp_path)
        written = file.write(self._report())
        assert "\\" not in "".join(written)
        assert "\\" not in file.markdown(self._report())

    def test_the_report_lists_the_team_owned_files(self, tmp_path: Path) -> None:
        report = self._report().model_copy(update={"team_owned": list(self.TEAM_FILES)})
        AdoptionReportFile(tmp_path).write(report)
        section = self._section((tmp_path / self.MARKDOWN_PATH).read_text(encoding="utf-8"), "Team-owned")
        for path in self.TEAM_FILES:
            assert path in section

    def test_a_renamed_clash_gives_its_choice_and_final_name(self, tmp_path: Path) -> None:
        line = self._clash_line(tmp_path, ClashChoice.RENAME, None)
        assert "rename" in line
        assert self.RENAMED_PATH in line
        assert "hides the harness command" not in line

    def test_an_override_names_the_harness_command_it_hides(self, tmp_path: Path) -> None:
        line = self._clash_line(tmp_path, ClashChoice.OVERRIDE, self.HIDDEN)
        assert "override" in line
        assert f"hides the harness command {self.HIDDEN}" in line
        assert self.RENAMED_PATH not in line

    @pytest.mark.parametrize(("choice", "hidden_command"), [(ClashChoice.OVERRIDE, None), (ClashChoice.REPLACE, None)])
    def test_a_clash_that_hides_nothing_says_only_its_choice(
        self, tmp_path: Path, choice: ClashChoice, hidden_command: Optional[str]
    ) -> None:
        line = self._clash_line(tmp_path, choice, hidden_command)
        assert choice.value in line
        assert self.RENAMED_PATH not in line
        assert "hides the harness command" not in line
