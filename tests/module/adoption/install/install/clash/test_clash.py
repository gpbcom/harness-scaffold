from __future__ import annotations

import asyncio
from pathlib import Path
from typing import ClassVar, Dict

import pytest

from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.file.text.text import TextFile
from hscaffold.engine.managed.file.manifest.manifest import ManifestFile
from hscaffold.extension.registry.registry import Registry
from hscaffold.model.module.adoption.state.state import AdoptState
from hscaffold.model.module.adoption.step.option.option import AdoptOptions
from hscaffold.module.adoption.install.config.config import AdoptedConfig
from hscaffold.module.adoption.install.install import AdoptionInstall
from tests.module.adoption.install.install.helpers import (
    BACKUPS,
    a_state,
    an_install,
    folder_hash,
)


class TestAdoptionClash:
    BOARD: ClassVar[str] = ".claude/skills/board/SKILL.md"
    RENAMED: ClassVar[str] = ".claude/skills/board-team/SKILL.md"
    NUMBERED: ClassVar[str] = ".claude/skills/board-team-2/SKILL.md"
    PLANNER: ClassVar[str] = ".claude/agents/planner.md"
    PLANNER_RENAMED: ClassVar[str] = ".claude/agents/planner-team.md"
    TEAM_BOARD: ClassVar[bytes] = b"# Board\n\nThe board skill the team wrote.\n"
    TEAM_PLANNER: ClassVar[bytes] = b"# Planner\n\nThe planner the team wrote.\n"
    OVERRIDE: ClassVar[str] = ".hscaffold/overrides/.claude/skills/board/SKILL.md"

    def _write(self, root: Path, files: Dict[str, bytes]) -> None:
        for path, content in files.items():
            (root / path).parent.mkdir(parents=True, exist_ok=True)
            (root / path).write_bytes(content)

    def _clashing(self, project: Path) -> AdoptState:
        state = a_state(project)
        self._write(project, {self.BOARD: self.TEAM_BOARD})
        return state

    def _harness_bytes(self, state: AdoptState, home: Path, path: str) -> bytes:
        install, _ = an_install(state, home)
        rendered = install.render(AdoptedConfig(Registry()).build(state))
        return next(content for managed, content in rendered if managed.path == path)

    def test_the_question_offers_rename_first(self, project: Path, home: Path) -> None:
        install, probe = an_install(self._clashing(project), home, answers="\nn\n", interactive=True)
        before = folder_hash(project)
        assert asyncio.run(install.install()) == ExitCode.SUCCESS
        assert folder_hash(project) == before
        output = " ".join(probe.output.getvalue().split())
        assert f"{self.BOARD} has the name of a harness file." in output
        assert "(rename/override/replace) [rename]" in output
        assert install.changes is not None
        reasons = {change.path: change.reason for change in install.changes.changes if change.kind == "kept"}
        assert reasons == {self.BOARD: AdoptionInstall.CLASH_REASON.format(renamed_to=self.RENAMED)}

    @pytest.mark.parametrize("answer", ["rename", ""], ids=["typed", "default"])
    def test_rename_moves_the_team_file_and_writes_the_harness_skill(
        self, project: Path, home: Path, answer: str
    ) -> None:
        state = self._clashing(project)
        expected = self._harness_bytes(state, home, self.BOARD)
        install, _ = an_install(state, home, answers=f"{answer}\ny\n", interactive=True)
        assert asyncio.run(install.install()) == ExitCode.SUCCESS
        assert (project / self.RENAMED).read_bytes() == self.TEAM_BOARD
        assert (project / self.BOARD).read_bytes() == expected
        manifest = ManifestFile().read(project)
        assert manifest is not None
        moved = manifest.entry(self.RENAMED)
        written = manifest.entry(self.BOARD)
        assert moved is not None
        assert written is not None
        assert moved.owner == "team"
        assert written.owner == "engine"
        assert install.report is not None
        assert self.RENAMED in install.report.team_owned

    def test_rename_takes_a_number_when_the_suffixed_name_is_taken(self, project: Path, home: Path) -> None:
        other = b"# The team's other board\n"
        state = self._clashing(project)
        self._write(project, {self.RENAMED: other})
        install, probe = an_install(state, home, answers="rename\ny\n", interactive=True)
        assert asyncio.run(install.install()) == ExitCode.SUCCESS
        assert (project / self.RENAMED).read_bytes() == other
        assert (project / self.NUMBERED).read_bytes() == self.TEAM_BOARD
        assert self.NUMBERED in " ".join(probe.output.getvalue().split())
        assert install.report is not None
        assert install.report.team_owned == sorted([self.RENAMED, self.NUMBERED])

    def test_override_keeps_the_team_file_as_an_override_and_names_the_hidden_command(
        self, project: Path, home: Path
    ) -> None:
        install, _ = an_install(self._clashing(project), home, answers="override\ny\n", interactive=True)
        assert asyncio.run(install.install()) == ExitCode.SUCCESS
        assert (project / self.OVERRIDE).read_bytes() == self.TEAM_BOARD
        assert (project / self.BOARD).read_bytes() == self.TEAM_BOARD
        manifest = ManifestFile().read(project)
        assert manifest is not None
        entry = manifest.entry(self.BOARD)
        assert entry is not None
        assert entry.override == self.OVERRIDE
        assert install.report is not None
        assert [(clash.choice, clash.hidden_command) for clash in install.report.clashes] == [("override", "board")]
        report = (project / ".hscaffold" / "adoption" / "report.md").read_text(encoding="utf-8")
        assert "hides the harness command board" in report

    def test_replace_backs_the_team_file_up_with_its_hash_and_writes_the_harness_skill(
        self, project: Path, home: Path
    ) -> None:
        state = self._clashing(project)
        expected = self._harness_bytes(state, home, self.BOARD)
        install, _ = an_install(state, home, answers="replace\ny\n", interactive=True)
        assert asyncio.run(install.install()) == ExitCode.SUCCESS
        assert (project / self.BOARD).read_bytes() == expected
        assert (project / BACKUPS / self.BOARD).read_bytes() == self.TEAM_BOARD
        assert not (project / self.RENAMED).exists()
        assert install.report is not None
        saved = {item.original: item.sha256 for item in install.report.backups}
        assert saved[self.BOARD] == TextFile().digest(self.TEAM_BOARD).split(":")[-1]
        assert [clash.choice for clash in install.report.clashes] == ["replace"]
        assert self.BOARD not in install.report.team_owned

    def test_identical_bytes_are_no_clash(self, project: Path, home: Path) -> None:
        state = a_state(project)
        self._write(project, {self.BOARD: self._harness_bytes(state, home, self.BOARD)})
        install, probe = an_install(state, home, options=AdoptOptions(assume_yes=True))
        assert asyncio.run(install.install()) == ExitCode.SUCCESS
        assert "has the name of a harness file" not in " ".join(probe.output.getvalue().split())
        assert not (project / self.RENAMED).exists()
        manifest = ManifestFile().read(project)
        assert manifest is not None
        entry = manifest.entry(self.BOARD)
        assert entry is not None
        assert entry.owner == "engine"
        assert install.report is not None
        assert install.report.clashes == []
        assert install.report.team_owned == []

    def test_with_no_terminal_and_yes_every_clash_is_renamed_and_reported(self, project: Path, home: Path) -> None:
        state = self._clashing(project)
        self._write(project, {self.PLANNER: self.TEAM_PLANNER})
        install, _ = an_install(state, home, options=AdoptOptions(assume_yes=True))
        assert asyncio.run(install.install()) == ExitCode.SUCCESS
        assert (project / self.RENAMED).read_bytes() == self.TEAM_BOARD
        assert (project / self.PLANNER_RENAMED).read_bytes() == self.TEAM_PLANNER
        assert install.report is not None
        assert [(clash.path, clash.renamed_to, clash.choice) for clash in install.report.clashes] == [
            (self.PLANNER, self.PLANNER_RENAMED, "rename"),
            (self.BOARD, self.RENAMED, "rename"),
        ]
        report = (project / ".hscaffold" / "adoption" / "report.md").read_text(encoding="utf-8")
        for text in (self.BOARD, self.RENAMED, self.PLANNER, self.PLANNER_RENAMED):
            assert text in report

    def test_with_no_terminal_and_no_yes_nothing_is_written_and_each_clash_is_listed(
        self, project: Path, home: Path
    ) -> None:
        state = self._clashing(project)
        self._write(project, {self.PLANNER: self.TEAM_PLANNER})
        install, probe = an_install(state, home)
        before = folder_hash(project)
        assert asyncio.run(install.install()) == ExitCode.FAILURE
        assert folder_hash(project) == before
        assert not (project / ".hscaffold").exists()
        assert install.report is None
        output = " ".join(probe.output.getvalue().split())
        for path, renamed in ((self.BOARD, self.RENAMED), (self.PLANNER, self.PLANNER_RENAMED)):
            assert path in output
            assert AdoptionInstall.CLASH_REASON.format(renamed_to=renamed) in output
