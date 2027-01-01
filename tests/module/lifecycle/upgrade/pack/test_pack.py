from __future__ import annotations

# Standard library imports
import asyncio
import json
from pathlib import Path
from typing import Callable, ClassVar, List, Tuple

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.engine.managed.file.manifest.manifest import ManifestFile
from hscaffold.extension.registry.source.source import PackSource
from hscaffold.model.extension.registry.source.enums import PackKind
from hscaffold.model.module.lifecycle.root.roots import ScopeRoots
from hscaffold.module.lifecycle.upgrade.upgrade import Upgrade
from tests.extension.registry.source.local_source import LocalSource
from tests.module.lifecycle.pack.install.install.helpers import (
    CLEAN_COMMAND,
    HOOK,
    SERVER,
    SKILL,
    hook_pack,
    server_pack,
    skill_pack,
)
from tests.module.lifecycle.tty import TtyProbe
from tests.module.rule.pack.project import RulePackProject


class TestPack:
    CONFIG: ClassVar[str] = (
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
        "- id: antigravity\n"
        "  scope: project\n"
    )
    SKILL_PATHS: ClassVar[List[str]] = [f".claude/skills/{SKILL}/SKILL.md", f".agents/skills/{SKILL}/SKILL.md"]
    MCP_FILES: ClassVar[List[str]] = [".mcp.json", ".agents/mcp_config.json"]

    def _pin(self, root: Path, kind: PackKind, source: LocalSource) -> None:
        packs = PackSource(root)
        packs.install(asyncio.run(packs.preview(kind, source.url)))

    def _upgraded(self, tmp_path: Path, build: Callable[[str], LocalSource]) -> Tuple[Path, str]:
        root = tmp_path / "project"
        root.mkdir()
        (root / "harness.yaml").write_text(self.CONFIG, encoding="utf-8")
        self._pin(root, PackKind.SKILL, skill_pack(build))
        self._pin(root, PackKind.HOOK, hook_pack(build))
        self._pin(root, PackKind.MCP_SERVER, server_pack(build))
        probe = TtyProbe(interactive=False)
        upgrade = Upgrade(
            ScopeRoots(project=root, home=tmp_path / "home"),
            "1.0.0",
            assume_yes=True,
            console=TerminalConsole(probe=probe),
        )
        assert asyncio.run(upgrade.upgrade()) == ExitCode.SUCCESS, probe.output.getvalue()
        return root, probe.output.getvalue()

    @pytest.fixture
    def upgraded(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Tuple[Path, str]:
        (tmp_path / "home").mkdir()
        monkeypatch.setenv("HOME", str(tmp_path / "home"))
        return self._upgraded(tmp_path, RulePackProject.trust(tmp_path, monkeypatch))

    def test_the_skill_is_a_managed_file_in_the_skills_folder_of_each_tool(self, upgraded: Tuple[Path, str]) -> None:
        root, _ = upgraded
        manifest = ManifestFile().read(root)
        assert manifest is not None
        managed = {entry.path for entry in manifest.files}
        for path in self.SKILL_PATHS:
            assert path in managed
            assert "Review a change." in (root / path).read_text(encoding="utf-8")

    def test_the_hook_comes_after_the_guards_of_the_hook_surface(self, upgraded: Tuple[Path, str]) -> None:
        root, _ = upgraded
        settings = json.loads((root / ".claude" / "settings.json").read_text(encoding="utf-8"))
        commands = [hook["command"] for entry in settings["hooks"]["PreToolUse"] for hook in entry["hooks"]]
        assert CLEAN_COMMAND in commands
        assert commands.index(CLEAN_COMMAND) > commands.index("hscaffold hook guard-git")
        assert commands[-1] == CLEAN_COMMAND

    def test_the_server_is_written_into_each_mcp_file(self, upgraded: Tuple[Path, str]) -> None:
        root, _ = upgraded
        for path in self.MCP_FILES:
            servers = json.loads((root / path).read_text(encoding="utf-8"))["mcpServers"]
            assert servers[SERVER]["command"] == "team-server"
            assert servers[SERVER]["args"] == ["--stdio"]

    def test_the_environment_of_the_server_names_the_variable_and_holds_no_value(
        self, upgraded: Tuple[Path, str]
    ) -> None:
        root, _ = upgraded
        servers = json.loads((root / ".mcp.json").read_text(encoding="utf-8"))["mcpServers"]
        assert servers[SERVER]["env"] == {"TEAM_TOKEN": "${TEAM_TOKEN}"}

    def test_the_tool_with_no_hook_surface_is_reported_as_lacking_the_hook(self, upgraded: Tuple[Path, str]) -> None:
        _, output = upgraded
        assert HOOK in output
