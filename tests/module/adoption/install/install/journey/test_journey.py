from __future__ import annotations

import asyncio
from pathlib import Path
from typing import ClassVar, Dict

from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.engine.managed.file.manifest.manifest import ManifestFile
from hscaffold.model.core.config.ai.tool.enums import AiToolScope
from hscaffold.model.module.adoption.step.option.option import AdoptOptions
from hscaffold.model.module.lifecycle.root.roots import ScopeRoots
from hscaffold.module.lifecycle.doctor.doctor import Doctor
from hscaffold.module.lifecycle.uninstall.uninstall import Uninstall
from hscaffold.module.lifecycle.upgrade.upgrade import Upgrade
from tests.module.adoption.install.install.helpers import VERSION, a_state, an_install
from tests.module.lifecycle.tty import TtyProbe


class TestTeamOwnedJourney:
    BOARD: ClassVar[str] = ".claude/skills/board/SKILL.md"
    RENAMED: ClassVar[str] = ".claude/skills/board-team/SKILL.md"
    TEAM: ClassVar[Dict[str, bytes]] = {
        ".claude/skills/deploy/SKILL.md": b"# Deploy\n\nDeploy the application by hand.\n",
        ".claude/agents/mine.md": b"# Mine\n\nAn agent the team wrote.\n",
        ".claude/hooks/lint.py": b"print('lint')\n",
    }
    TEAM_BOARD: ClassVar[bytes] = b"# Board\n\nThe board skill the team wrote.\n"

    def _console(self) -> TerminalConsole:
        return TerminalConsole(probe=TtyProbe(interactive=False))

    def _unchanged(self, project: Path) -> None:
        for path, content in {**self.TEAM, self.RENAMED: self.TEAM_BOARD}.items():
            assert (project / path).read_bytes() == content, path

    def _drift_passes(self, roots: ScopeRoots) -> None:
        doctor = Doctor(
            roots, VERSION, scope=AiToolScope.PROJECT, drift_only=True, console=self._console(), git_host=False
        )
        diagnostic = asyncio.run(doctor.diagnose())
        assert diagnostic.exit_code == ExitCode.SUCCESS, diagnostic.checks

    def test_team_files_survive_adoption_two_upgrades_and_the_uninstall(self, project: Path, home: Path) -> None:
        state = a_state(project)
        for path, content in {**self.TEAM, self.BOARD: self.TEAM_BOARD}.items():
            (project / path).parent.mkdir(parents=True, exist_ok=True)
            (project / path).write_bytes(content)
        roots = ScopeRoots(project=project, home=home)

        install, _ = an_install(state, home, options=AdoptOptions(assume_yes=True))
        assert asyncio.run(install.install()) == ExitCode.SUCCESS
        self._unchanged(project)
        manifest = ManifestFile().read(project)
        assert manifest is not None
        for path in (*self.TEAM, self.RENAMED):
            entry = manifest.entry(path)
            assert entry is not None, path
            assert entry.owner == "team"
        self._drift_passes(roots)

        for _ in range(2):
            assert (
                asyncio.run(Upgrade(roots, VERSION, assume_yes=True, console=self._console()).upgrade())
                == ExitCode.SUCCESS
            )
            self._unchanged(project)
            self._drift_passes(roots)

        uninstall = Uninstall(roots, AiToolScope.PROJECT, assume_yes=True, console=self._console())
        assert asyncio.run(uninstall.uninstall()) == ExitCode.SUCCESS
        self._unchanged(project)
        assert not (project / self.BOARD).exists()
