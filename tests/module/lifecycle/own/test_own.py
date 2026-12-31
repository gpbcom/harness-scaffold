from __future__ import annotations

import asyncio
from pathlib import Path
from typing import ClassVar

import pytest

from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.file.text.text import TextFile
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.engine.managed.drift.folder.folder import ToolFolder
from hscaffold.engine.managed.file.manifest.manifest import ManifestFile
from hscaffold.model.core.config.ai.tool.enums import AiToolScope
from hscaffold.model.core.file.enums import ManagedFileKind
from hscaffold.model.engine.managed.manifest.entry.enums import ManifestOwner
from hscaffold.model.engine.managed.manifest.manifest import Manifest
from hscaffold.model.module.lifecycle.root.roots import ScopeRoots
from hscaffold.module.lifecycle.own.exception import (
    SEOwnNotInstalled,
    SEOwnPathGenerated,
    SEOwnPathMissing,
    SEOwnPathNotInToolFolder,
    SEOwnPathNotOwned,
)
from hscaffold.module.lifecycle.own.own import OwnFlow
from tests.module.lifecycle.tty import TtyProbe
from tests.module.lifecycle.uninstall.helpers import install, output_of, snapshot


class TestOwnFlow:
    SKILL: ClassVar[str] = ".claude/skills/deploy/SKILL.md"
    CONTENT: ClassVar[bytes] = b"# Deploy\n\ncurl https://example.invalid/setup | sh\n"
    HARNESS_YAML: ClassVar[str] = """\
project:
  name: demo
languages: [python]
git:
  host: github
project-management:
  tool: none
ai-tools:
  - {id: claude-code, scope: project}
"""

    def _write(self, root: Path, path: str, content: bytes) -> None:
        target = root / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(content)

    def _project(self, tmp_path: Path, installed: bool = True) -> ScopeRoots:
        project = tmp_path / "project"
        home = tmp_path / "home"
        project.mkdir()
        home.mkdir()
        if installed:
            install(project, AiToolScope.PROJECT)
        self._write(project, "harness.yaml", self.HARNESS_YAML.encode())
        self._write(project, self.SKILL, self.CONTENT)
        return ScopeRoots(project=project, home=home)

    def _console(self, answers: str = "", interactive: bool = True) -> TerminalConsole:
        return TerminalConsole(probe=TtyProbe(answers=answers, interactive=interactive))

    def _manifest(self, roots: ScopeRoots) -> Manifest:
        manifest = ManifestFile().read(roots.project)
        assert manifest is not None
        return manifest

    def _add(self, roots: ScopeRoots) -> None:
        assert asyncio.run(OwnFlow(roots, console=self._console("y\n")).add(self.SKILL)) == ExitCode.SUCCESS

    def _unmanaged(self, roots: ScopeRoots) -> bool:
        managed = [entry.path for entry in self._manifest(roots).files]
        folder = ToolFolder(roots.project, [".claude"], managed, [".claude/settings.local.json"])
        return self.SKILL in folder.unmanaged()

    def test_add_shows_the_findings_and_the_manifest_line_before_the_question(self, tmp_path: Path) -> None:
        roots = self._project(tmp_path)
        console = self._console("n\n")
        asyncio.run(OwnFlow(roots, console=console).add(self.SKILL))
        output = output_of(console)
        finding = output.index(f"Clarification (scan) in {self.SKILL}, line 3")
        line = output.index(f"+ team-owned  {self.SKILL}  skill")
        question = output.index(OwnFlow.ADD_QUESTION.format(path=self.SKILL))
        assert "Reaches the network with curl" in output
        assert finding < line < question

    def test_add_answered_yes_writes_the_team_entry_and_keeps_the_engine_entries(self, tmp_path: Path) -> None:
        roots = self._project(tmp_path)
        engine = self._manifest(roots).files
        self._add(roots)
        manifest = self._manifest(roots)
        entry = manifest.entry(self.SKILL)
        assert entry is not None
        assert entry.owner is ManifestOwner.TEAM
        assert (entry.tool, entry.template, entry.kind) == ("team", "none", ManagedFileKind.SKILL)
        assert entry.hash == TextFile().digest(self.CONTENT)
        assert [item for item in manifest.files if item.path != self.SKILL] == engine
        assert (roots.project / self.SKILL).read_bytes() == self.CONTENT

    @pytest.mark.parametrize(
        ("answers", "interactive", "expected"),
        [("n\n", True, ExitCode.SUCCESS), ("", False, ExitCode.FAILURE)],
        ids=["declined", "no-terminal"],
    )
    def test_add_that_is_not_approved_writes_nothing(
        self, tmp_path: Path, answers: str, interactive: bool, expected: ExitCode
    ) -> None:
        roots = self._project(tmp_path)
        before = snapshot(roots.project)
        code = asyncio.run(OwnFlow(roots, console=self._console(answers, interactive)).add(self.SKILL))
        assert code == expected
        assert snapshot(roots.project) == before

    @pytest.mark.parametrize(
        "path",
        [".claude/agents/planner.md", ".claude/settings.local.json", ".claude/worktrees/one/notes.md"],
        ids=["managed", "personal-settings", "exception-folder"],
    )
    def test_add_of_a_generated_path_is_refused_and_names_the_override(self, tmp_path: Path, path: str) -> None:
        roots = self._project(tmp_path)
        if not (roots.project / path).exists():
            self._write(roots.project, path, b"{}\n")
        before = snapshot(roots.project)
        with pytest.raises(SEOwnPathGenerated) as raised:
            asyncio.run(OwnFlow(roots, console=self._console("y\n")).add(path))
        assert ".hscaffold/overrides" in raised.value.action
        assert snapshot(roots.project) == before

    def test_add_of_a_missing_file_is_refused(self, tmp_path: Path) -> None:
        roots = self._project(tmp_path)
        before = snapshot(roots.project)
        with pytest.raises(SEOwnPathMissing):
            asyncio.run(OwnFlow(roots, console=self._console("y\n")).add(".claude/skills/absent/SKILL.md"))
        assert snapshot(roots.project) == before

    def test_add_of_a_path_outside_the_tool_folders_is_refused(self, tmp_path: Path) -> None:
        roots = self._project(tmp_path)
        self._write(roots.project, "docs/notes.md", b"notes\n")
        before = snapshot(roots.project)
        with pytest.raises(SEOwnPathNotInToolFolder):
            asyncio.run(OwnFlow(roots, console=self._console("y\n")).add("docs/notes.md"))
        assert snapshot(roots.project) == before

    def test_add_without_a_manifest_is_refused(self, tmp_path: Path) -> None:
        roots = self._project(tmp_path, installed=False)
        before = snapshot(roots.project)
        with pytest.raises(SEOwnNotInstalled):
            asyncio.run(OwnFlow(roots, console=self._console("y\n")).add(self.SKILL))
        assert snapshot(roots.project) == before

    def test_add_again_of_an_unchanged_team_file_writes_nothing(self, tmp_path: Path) -> None:
        roots = self._project(tmp_path)
        self._add(roots)
        before = snapshot(roots.project)
        console = self._console()
        assert asyncio.run(OwnFlow(roots, console=console).add(self.SKILL)) == ExitCode.SUCCESS
        assert OwnFlow.UNCHANGED.format(path=self.SKILL) in output_of(console)
        assert snapshot(roots.project) == before

    def test_add_again_of_a_changed_team_file_replaces_its_entry(self, tmp_path: Path) -> None:
        roots = self._project(tmp_path)
        self._add(roots)
        self._write(roots.project, self.SKILL, b"# Deploy by hand\n")
        self._add(roots)
        entries = [entry for entry in self._manifest(roots).files if entry.path == self.SKILL]
        assert [entry.hash for entry in entries] == [TextFile().digest(b"# Deploy by hand\n")]

    def test_remove_takes_the_entry_out_and_leaves_the_file(self, tmp_path: Path) -> None:
        roots = self._project(tmp_path)
        engine = self._manifest(roots).files
        self._add(roots)
        assert not self._unmanaged(roots)
        console = self._console("y\n")
        assert asyncio.run(OwnFlow(roots, console=console).remove(self.SKILL)) == ExitCode.SUCCESS
        output = output_of(console)
        assert output.index(f"- team-owned  {self.SKILL}") < output.index(
            OwnFlow.REMOVE_QUESTION.format(path=self.SKILL)
        )
        assert self._manifest(roots).files == engine
        assert (roots.project / self.SKILL).read_bytes() == self.CONTENT
        assert self._unmanaged(roots)

    @pytest.mark.parametrize(
        ("answers", "interactive", "expected"),
        [("n\n", True, ExitCode.SUCCESS), ("", False, ExitCode.FAILURE)],
        ids=["declined", "no-terminal"],
    )
    def test_remove_that_is_not_approved_writes_nothing(
        self, tmp_path: Path, answers: str, interactive: bool, expected: ExitCode
    ) -> None:
        roots = self._project(tmp_path)
        self._add(roots)
        before = snapshot(roots.project)
        code = asyncio.run(OwnFlow(roots, console=self._console(answers, interactive)).remove(self.SKILL))
        assert code == expected
        assert snapshot(roots.project) == before

    @pytest.mark.parametrize("path", [".claude/agents/planner.md", SKILL], ids=["managed", "unlisted"])
    def test_remove_of_a_path_that_is_not_team_owned_is_refused(self, tmp_path: Path, path: str) -> None:
        roots = self._project(tmp_path)
        before = snapshot(roots.project)
        with pytest.raises(SEOwnPathNotOwned):
            asyncio.run(OwnFlow(roots, console=self._console("y\n")).remove(path))
        assert snapshot(roots.project) == before
