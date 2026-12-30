from __future__ import annotations

import asyncio
from pathlib import Path
from typing import ClassVar, Dict

import pytest

from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.file.text.text import TextFile
from hscaffold.engine.managed.file.manifest.manifest import ManifestFile
from hscaffold.model.module.adoption.rule.rule import ExtractedRule
from hscaffold.model.module.adoption.rule.source.enums import RuleSourceKind
from hscaffold.model.module.adoption.rule.source.source import RuleSource
from hscaffold.model.module.adoption.step.option.option import AdoptOptions
from tests.module.adoption.install.install.helpers import (
    BACKUPS,
    a_rule,
    a_state,
    an_install,
    files_of,
    folder_hash,
)


class TestAdoptionTeamFiles:
    TEAM: ClassVar[Dict[str, bytes]] = {
        ".claude/skills/deploy/SKILL.md": b"# Deploy\n\nDeploy the application by hand.\n",
        ".claude/agents/mine.md": b"# Mine\n\nAn agent the team wrote.\n",
        ".claude/hooks/lint.py": b"print('lint')\n",
    }
    PERSONAL: ClassVar[str] = ".claude/settings.local.json"
    OTHER_TOOL: ClassVar[str] = ".cursor/rules/team.mdc"
    GLOBAL_FILE: ClassVar[str] = ".claude/skills/everywhere/SKILL.md"
    RULE_FILE: ClassVar[str] = ".claude/rules/style.md"
    RULE_BYTES: ClassVar[bytes] = b"# Style\n\nFunctions are typed.\n"

    def _write(self, root: Path, files: Dict[str, bytes]) -> None:
        for path, content in files.items():
            (root / path).parent.mkdir(parents=True, exist_ok=True)
            (root / path).write_bytes(content)

    def _adopted_rule(self) -> ExtractedRule:
        source = RuleSource(kind=RuleSourceKind.AI_INSTRUCTION, path=self.RULE_FILE, line_start=3, read_by="claude")
        return a_rule(1, "Functions are typed.").model_copy(update={"sources": [source]})

    def test_the_preview_shows_the_team_files_as_kept_and_writes_nothing(self, project: Path, home: Path) -> None:
        state = a_state(project)
        self._write(project, self.TEAM)
        install, probe = an_install(state, home, answers="n\n", interactive=True)
        before = folder_hash(project)
        assert asyncio.run(install.install()) == ExitCode.SUCCESS
        assert folder_hash(project) == before
        assert install.changes is not None
        kept = {change.path: change.reason for change in install.changes.changes if change.kind == "kept"}
        assert kept == dict.fromkeys(self.TEAM, "kept, team-owned")
        assert "kept, team-owned" in " ".join(probe.output.getvalue().split())

    def test_confirmed_team_files_are_listed_team_owned_with_their_bytes_unchanged(
        self, project: Path, home: Path
    ) -> None:
        state = a_state(project)
        self._write(project, self.TEAM)
        install, _ = an_install(state, home, answers="y\n", interactive=True)
        assert asyncio.run(install.install()) == ExitCode.SUCCESS
        manifest = ManifestFile().read(project)
        assert manifest is not None
        for path, content in self.TEAM.items():
            assert (project / path).read_bytes() == content
            entry = manifest.entry(path)
            assert entry is not None
            assert (entry.owner, entry.tool, entry.template) == ("team", "team", "none")
            assert entry.hash == TextFile().digest(content)
        assert install.report is not None
        assert install.report.team_owned == sorted(self.TEAM)

    def test_personal_settings_another_tool_and_the_global_scope_are_not_listed(
        self, project: Path, home: Path
    ) -> None:
        state = a_state(project)
        self._write(project, {**self.TEAM, self.PERSONAL: b"{}\n", self.OTHER_TOOL: b"Cursor rule.\n"})
        self._write(home, {self.GLOBAL_FILE: b"# Everywhere\n"})
        install, _ = an_install(state, home, options=AdoptOptions(assume_yes=True))
        assert asyncio.run(install.install()) == ExitCode.SUCCESS
        manifest = ManifestFile().read(project)
        assert manifest is not None
        for path in (self.PERSONAL, self.OTHER_TOOL, self.GLOBAL_FILE):
            assert manifest.entry(path) is None
        assert install.report is not None
        assert install.report.team_owned == sorted(self.TEAM)

    @pytest.mark.parametrize(
        ("answers", "assume_yes"), [("y\n\n", False), ("", True)], ids=["empty-answer", "yes-option"]
    )
    def test_a_rule_file_whose_rules_were_all_adopted_is_kept_by_default(
        self, project: Path, home: Path, answers: str, assume_yes: bool
    ) -> None:
        state = a_state(project, rules=[self._adopted_rule()])
        self._write(project, {self.RULE_FILE: self.RULE_BYTES})
        options = AdoptOptions(assume_yes=assume_yes)
        install, _ = an_install(state, home, options=options, answers=answers, interactive=not assume_yes)
        assert asyncio.run(install.install()) == ExitCode.SUCCESS
        assert (project / self.RULE_FILE).read_bytes() == self.RULE_BYTES
        assert install.report is not None
        assert install.report.team_owned == [self.RULE_FILE]

    def test_a_rule_file_is_removed_after_its_backup_when_the_person_says_yes(self, project: Path, home: Path) -> None:
        state = a_state(project, rules=[self._adopted_rule()])
        self._write(project, {self.RULE_FILE: self.RULE_BYTES})
        install, probe = an_install(state, home, answers="y\ny\n", interactive=True)
        assert asyncio.run(install.install()) == ExitCode.SUCCESS
        assert not (project / self.RULE_FILE).exists()
        assert (project / BACKUPS / self.RULE_FILE).read_bytes() == self.RULE_BYTES
        manifest = ManifestFile().read(project)
        assert manifest is not None
        assert manifest.entry(self.RULE_FILE) is None
        assert install.report is not None
        assert install.report.team_owned == []
        assert f"Remove {self.RULE_FILE}?" in " ".join(probe.output.getvalue().split())

    def test_a_second_run_changes_nothing_and_offers_a_new_file(self, project: Path, home: Path) -> None:
        state = a_state(project)
        self._write(project, self.TEAM)
        first, _ = an_install(state, home, options=AdoptOptions(assume_yes=True))
        assert asyncio.run(first.install()) == ExitCode.SUCCESS
        before = folder_hash(project)
        second, probe = an_install(a_state(project), home, options=AdoptOptions(assume_yes=True))
        assert asyncio.run(second.install()) == ExitCode.SUCCESS
        assert folder_hash(project) == before
        assert "Nothing to change" in probe.output.getvalue()
        added = ".claude/skills/notes/SKILL.md"
        self._write(project, {added: b"# Notes\n"})
        untouched = files_of(project)
        third, _ = an_install(a_state(project), home, options=AdoptOptions(assume_yes=True))
        assert asyncio.run(third.install()) == ExitCode.SUCCESS
        assert files_of(project) == untouched
        manifest = ManifestFile().read(project)
        assert manifest is not None
        entry = manifest.entry(added)
        assert entry is not None
        assert entry.owner == "team"
        assert third.report is not None
        assert third.report.team_owned == sorted([*self.TEAM, added])
