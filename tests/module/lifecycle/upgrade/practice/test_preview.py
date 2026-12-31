from __future__ import annotations

import asyncio
import json
import re
from pathlib import Path
from typing import List, Tuple

import pytest

from hscaffold.core.config.file import HarnessConfigFile
from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.engine.managed.override.override import OverrideFolder
from hscaffold.model.core.config.ai.tool.enums import AiToolScope
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.engine.managed.file.file import ManagedFile
from hscaffold.model.module.lifecycle.root.roots import ScopeRoots
from hscaffold.module.lifecycle.upgrade.render.render import ScopeRender
from hscaffold.module.lifecycle.upgrade.upgrade import Upgrade
from hscaffold.module.setup.generation.step.file.file import StepFiles
from tests.module.lifecycle.tty import TtyProbe
from tests.module.lifecycle.upgrade.upgrade.helpers import ENGINE_VERSION, snapshot


class TestPracticePreview:
    INSTRUCTION_PATHS: Tuple[str, ...] = ("CLAUDE.md", ".claude/rules/index.md", "AGENTS.md", "GEMINI.md")
    SETTINGS_PATH: str = ".claude/settings.json"
    START: str = "<!-- hscaffold:commands:start -->"
    CONFIG_TEXT: str = (
        "project:\n"
        "  name: demo\n"
        "languages:\n"
        "- python\n"
        "git:\n"
        "  host: github\n"
        "project-management:\n"
        "  tool: none\n"
        "ai-tools:\n"
        "- id: claude-code\n"
        "  scope: project\n"
        "- id: codex\n"
        "  scope: project\n"
        "- id: gemini\n"
        "  scope: project\n"
    )

    def _roots(self, tmp_path: Path) -> ScopeRoots:
        project = tmp_path / "project"
        home = tmp_path / "home"
        project.mkdir()
        home.mkdir()
        (project / "harness.yaml").write_bytes(self.CONFIG_TEXT.encode())
        return ScopeRoots(project=project, home=home)

    def _config(self, roots: ScopeRoots) -> HarnessConfig:
        return HarnessConfigFile().load(roots.project / "harness.yaml")

    def _extend_claude_md(self, roots: ScopeRoots) -> None:
        folder = roots.project / OverrideFolder.DEFAULT_FOLDER
        folder.mkdir(parents=True)
        header = OverrideFolder(roots.project).header("CLAUDE.md")
        (folder / "CLAUDE.md").write_bytes(f"{header}\nOur own rules.\n".encode())

    def _rendered(self, roots: ScopeRoots) -> List[Tuple[ManagedFile, bytes]]:
        files, _ = ScopeRender(roots.project, AiToolScope.PROJECT).render(self._config(roots))
        return files

    def _as_before(self, path: str, data: bytes) -> bytes:
        if path in self.INSTRUCTION_PATHS:
            block = rb"\n*<!-- hscaffold:commands:start -->.*?<!-- hscaffold:commands:end -->\n"
            return re.sub(block, b"\n", data, flags=re.DOTALL)
        if path == self.SETTINGS_PATH:
            settings = json.loads(data)
            for entries in settings["hooks"].values():
                for entry in entries:
                    for hook in entry["hooks"]:
                        hook.pop("onFailure", None)
            return (json.dumps(settings, indent=2) + "\n").encode("utf-8")
        return data

    def _install_previous_version(self, roots: ScopeRoots) -> None:
        files = [(managed, self._as_before(managed.path, data)) for managed, data in self._rendered(roots)]
        StepFiles(ENGINE_VERSION).write(roots.project, AiToolScope.PROJECT, files)

    def _preview(self, roots: ScopeRoots) -> str:
        probe = TtyProbe()
        upgrade = Upgrade(roots, ENGINE_VERSION, dry_run=True, console=TerminalConsole(probe=probe))

        assert asyncio.run(upgrade.upgrade()) == ExitCode.SUCCESS
        return probe.output.getvalue()

    def _is_listed_as_changed(self, output: str, path: str) -> bool:
        return re.search(rf"changed +{re.escape(path)}(\s|$)", output, flags=re.MULTILINE) is not None

    @pytest.mark.parametrize("path", [*INSTRUCTION_PATHS, SETTINGS_PATH])
    def test_the_preview_lists_each_file_of_the_previous_version_as_changed(self, tmp_path: Path, path: str) -> None:
        roots = self._roots(tmp_path)
        self._install_previous_version(roots)
        before = snapshot(roots.project)

        output = self._preview(roots)

        assert self._is_listed_as_changed(output, path), output
        assert snapshot(roots.project) == before

    def test_an_override_of_claude_md_still_applies_to_the_previewed_text(self, tmp_path: Path) -> None:
        roots = self._roots(tmp_path)
        self._extend_claude_md(roots)
        self._install_previous_version(roots)

        output = self._preview(roots)
        previewed = {managed.path: (managed, data) for managed, data in self._rendered(roots)}
        managed, data = previewed["CLAUDE.md"]

        assert self._is_listed_as_changed(output, "CLAUDE.md"), output
        assert managed.override == f"{OverrideFolder.DEFAULT_FOLDER}/CLAUDE.md"
        assert self.START.encode("utf-8") in data
        assert b"Our own rules." in data
