from __future__ import annotations

import asyncio
from pathlib import Path

import pytest

from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.file.text.text import TextFile
from hscaffold.engine.managed.file.key.key import KeyManagedFile
from hscaffold.engine.managed.file.manifest.manifest import ManifestFile
from hscaffold.model.module.adoption.report.enums import ReportOutcome
from hscaffold.model.module.adoption.review.decision.decision import ReviewDecision
from hscaffold.model.module.adoption.review.decision.enums import DecisionStatus
from hscaffold.model.module.adoption.step.option.option import AdoptOptions
from hscaffold.module.adoption.install.exception import SEInstallAgentConfirmationError
from hscaffold.module.adoption.install.report.report import AdoptionReportFile
from hscaffold.module.adoption.install.view.view import InstallView
from hscaffold.module.adoption.review.file.file import ReviewFile
from tests.module.adoption.install.install.helpers import (
    BACKUPS,
    CLAUDE_MD,
    SORTED,
    TYPED,
    VERSION,
    a_gap,
    a_state,
    an_install,
    files_of,
    folder_hash,
)


class TestInstallConfirmation:
    def test_a_refused_confirmation_writes_nothing_and_makes_no_backup(self, project: Path, home: Path) -> None:
        install, probe = an_install(a_state(project), home, answers="n\n", interactive=True)
        before = folder_hash(project)
        assert asyncio.run(install.install()) == ExitCode.SUCCESS
        assert folder_hash(project) == before
        assert not (project / ".hscaffold").exists()
        assert install.report is None
        assert "CLAUDE.md" in probe.output.getvalue()

    def test_no_terminal_and_no_yes_prints_the_preview_and_writes_nothing(self, project: Path, home: Path) -> None:
        install, probe = an_install(a_state(project), home)
        before = folder_hash(project)
        assert asyncio.run(install.install()) == ExitCode.FAILURE
        assert folder_hash(project) == before
        assert install.report is None
        assert "CLAUDE.md" in probe.output.getvalue()
        assert "harness.yaml" in probe.output.getvalue()

    def test_a_person_who_answers_yes_installs_the_harness(self, project: Path, home: Path) -> None:
        install, _ = an_install(a_state(project), home, answers="y\n", interactive=True)
        assert asyncio.run(install.install()) == ExitCode.SUCCESS
        assert (project / "harness.yaml").is_file()

    def test_yes_writes_and_every_replaced_file_has_a_backup_with_the_same_bytes(
        self, project: Path, home: Path
    ) -> None:
        install, _ = an_install(a_state(project), home, options=AdoptOptions(assume_yes=True))
        assert asyncio.run(install.install()) == ExitCode.SUCCESS
        assert (project / "CLAUDE.md").read_bytes() != CLAUDE_MD
        assert (project / BACKUPS / "CLAUDE.md").read_bytes() == CLAUDE_MD
        assert install.report is not None
        replaced = {entry.original: entry for entry in install.report.backups}
        assert "CLAUDE.md" in replaced
        assert replaced["CLAUDE.md"].backup == f"{BACKUPS}/CLAUDE.md"
        assert replaced["CLAUDE.md"].sha256 == TextFile().digest(CLAUDE_MD).split(":")[-1]

    def test_every_replaced_file_of_an_existing_setup_is_backed_up(self, project: Path, home: Path) -> None:
        originals = {".claude/settings.json": b"{}\n", ".claude/agents/planner.md": b"# My planner\n"}
        for path, content in originals.items():
            (project / path).parent.mkdir(parents=True, exist_ok=True)
            (project / path).write_bytes(content)
        install, _ = an_install(a_state(project), home, options=AdoptOptions(assume_yes=True))
        asyncio.run(install.install())
        for path, content in originals.items():
            assert (project / BACKUPS / path).read_bytes() == content

    def test_every_new_and_replaced_file_is_in_the_manifest_with_its_hash(self, project: Path, home: Path) -> None:
        before = files_of(project)
        install, _ = an_install(a_state(project), home, options=AdoptOptions(assume_yes=True))
        asyncio.run(install.install())
        written = {path for path, content in files_of(project).items() if before.get(path) != content} - {
            "harness.yaml"
        }
        manifest = ManifestFile().read(project)
        assert manifest is not None
        entries = {entry.path: entry.hash for entry in manifest.files}
        assert written
        key_files = KeyManagedFile()
        for path in written:
            content = (project / path).read_bytes()
            if key_files.spec(path) is None:
                assert entries[path] == TextFile().digest(content)
            else:
                assert entries[path] == key_files.digest(key_files.part(path, content))
        assert install.report is not None
        assert sorted(install.report.installed) == sorted(entries)

    def test_the_report_is_written_with_the_rules_the_backups_and_what_was_not_read(
        self, project: Path, home: Path
    ) -> None:
        state = a_state(project)
        state.not_read = [a_gap()]
        ReviewFile(project).write(
            [ReviewDecision(id="AR-03", statement="Names are short.", status=DecisionStatus.REJECTED)]
        )
        install, probe = an_install(state, home, options=AdoptOptions(assume_yes=True))
        assert asyncio.run(install.install()) == ExitCode.SUCCESS
        report = AdoptionReportFile(project).read()
        assert report is not None
        assert report == install.report
        assert report.outcome is ReportOutcome.INSTALLED
        assert report.tool_version == VERSION
        assert [(rule.statement, rule.status.value) for rule in report.rules] == [
            (TYPED, "confirmed"),
            (SORTED, "confirmed"),
        ]
        assert all(rule.sources[0].path == "pyproject.toml" for rule in report.rules)
        by_status = {entry.key: entry.count for entry in report.counts.by_status}
        assert by_status["confirmed"] == 2
        assert by_status["rejected"] == 1
        assert {entry.key: entry.count for entry in report.counts.by_origin}["linter"] >= 2
        assert report.unenforced == ["AR-01"]
        assert a_gap() in report.not_read
        assert report.backups
        assert report.installed
        assert report.doctor is not None
        assert report.doctor.passed
        markdown = (project / AdoptionReportFile.FOLDER / AdoptionReportFile.MARKDOWN_NAME).read_text(encoding="utf-8")
        for text in (TYPED, "pyproject.toml:1", "notes/locked.md", f"{BACKUPS}/CLAUDE.md"):
            assert text in markdown
        screen = probe.output.getvalue()
        for label in (InstallView.RULES_LABEL, InstallView.UNENFORCED_LABEL, InstallView.BACKUPS_LABEL):
            assert label in screen

    def test_no_confirmed_rule_installs_the_harness_and_says_no_rule_was_adopted(
        self, project: Path, home: Path
    ) -> None:
        install, probe = an_install(a_state(project, []), home, options=AdoptOptions(assume_yes=True))
        assert asyncio.run(install.install()) == ExitCode.SUCCESS
        assert (project / "harness.yaml").is_file()
        manifest = ManifestFile().read(project)
        assert manifest is not None
        assert manifest.files
        assert install.report is not None
        assert install.report.outcome is ReportOutcome.INSTALLED
        assert install.report.rules == []
        assert InstallView.EMPTY_LINE in probe.output.getvalue()

    def test_an_agent_cannot_confirm_with_yes(self, project: Path, home: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        state = a_state(project)
        monkeypatch.setenv("HSCAFFOLD_AGENT", "1")
        install, _ = an_install(state, home, options=AdoptOptions(assume_yes=True))
        before = folder_hash(project)
        with pytest.raises(SEInstallAgentConfirmationError):
            asyncio.run(install.install())
        assert folder_hash(project) == before
