from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tomllib
from pathlib import Path
from typing import Dict, List

import pytest


class TestMarketplaceBuild:
    """Build the marketplace plugins as the release does, from the repository's real inputs."""

    ROOT = Path(__file__).resolve().parents[3]
    PLUGIN_SCRIPT = ROOT / "packaging" / "marketplaces" / "plugin.py"
    CHECK_SCRIPT = ROOT / "packaging" / "marketplaces" / "check.py"
    SKILLS_FOLDER = ROOT / "src" / "hscaffold" / "conf" / "templates" / "adapter" / "ai" / "command"
    MANIFESTS = {"claude-code": ".claude-plugin/plugin.json", "codex": ".codex-plugin/plugin.json"}
    INSTALL_SKILL = "hscaffold-install"
    TIMEOUT_S = 180

    def _run(self, script: Path, folder: Path) -> subprocess.CompletedProcess[str]:
        """Run one script of the release from the repository root, building into the folder."""
        env = {key: value for key, value in os.environ.items() if not key.startswith("HSCAFFOLD_")}
        env["HSCAFFOLD_MARKETPLACE_FOLDER"] = str(folder)
        return subprocess.run(
            [sys.executable, str(script.relative_to(self.ROOT))],
            env=env,
            cwd=self.ROOT,
            capture_output=True,
            text=True,
            encoding="utf-8",
            check=False,
            timeout=self.TIMEOUT_S,
        )

    def _build(self, tmp_path: Path) -> Path:
        """Build the plugins and give the folder that holds them."""
        folder = tmp_path / "marketplaces"
        built = self._run(self.PLUGIN_SCRIPT, folder)
        assert built.returncode == 0, built.stdout + built.stderr
        return folder

    def _plugins(self, folder: Path) -> Dict[str, Path]:
        """Give the plugin folder of each tool."""
        return {tool: folder / tool / "hscaffold" for tool in self.MANIFESTS}

    def _skills(self, plugin: Path) -> Dict[str, str]:
        """Give the text of each skill of a plugin by the skill's name."""
        folders = sorted((plugin / "skills").iterdir())
        return {folder.name: (folder / "SKILL.md").read_text(encoding="utf-8") for folder in folders}

    def _version(self) -> str:
        """Read the engine's version from the project file."""
        project = tomllib.loads((self.ROOT / "pyproject.toml").read_text(encoding="utf-8"))["project"]
        return str(project["version"])

    def _check_lines(self, tmp_path: Path) -> List[str]:
        """Build, check, and give the lines the check printed once it passed."""
        folder = self._build(tmp_path)
        checked = self._run(self.CHECK_SCRIPT, folder)
        assert checked.returncode == 0, checked.stdout + checked.stderr
        return checked.stdout.splitlines()

    def _status(self) -> str:
        """Give what git reports as changed or new in the repository."""
        return subprocess.run(
            ["git", "status", "--porcelain", "--untracked-files=all"],
            cwd=self.ROOT,
            capture_output=True,
            text=True,
            check=True,
            timeout=self.TIMEOUT_S,
        ).stdout

    def test_the_build_makes_exactly_one_plugin_for_claude_code_and_one_for_codex(self, tmp_path: Path) -> None:
        folder = tmp_path / "marketplaces"

        built = self._run(self.PLUGIN_SCRIPT, folder)

        assert built.returncode == 0, built.stdout + built.stderr
        assert sorted(path.name for path in folder.iterdir()) == sorted(self.MANIFESTS)
        plugins = self._plugins(folder)
        assert all(plugin.is_dir() for plugin in plugins.values())
        assert sorted(built.stdout.splitlines()) == sorted(str(plugin) for plugin in plugins.values())

    def test_each_plugin_carries_the_version_of_the_engine(self, tmp_path: Path) -> None:
        folder = self._build(tmp_path)

        versions = {
            tool: json.loads((plugin / self.MANIFESTS[tool]).read_text(encoding="utf-8"))["version"]
            for tool, plugin in self._plugins(folder).items()
        }

        assert versions == {tool: self._version() for tool in self.MANIFESTS}

    def test_each_plugin_holds_every_command_skill_of_the_engine_and_the_install_skill(self, tmp_path: Path) -> None:
        expected = {path.stem for path in self.SKILLS_FOLDER.glob("*.md")}
        assert expected
        folder = self._build(tmp_path)

        for tool, plugin in self._plugins(folder).items():
            assert set(self._skills(plugin)) == expected | {self.INSTALL_SKILL}, tool

    def test_no_skill_of_a_plugin_keeps_an_unfilled_placeholder(self, tmp_path: Path) -> None:
        folder = self._build(tmp_path)

        unfilled = [
            f"{tool}/{name}"
            for tool, plugin in self._plugins(folder).items()
            for name, text in self._skills(plugin).items()
            if "{{" in text
        ]

        assert unfilled == []

    @pytest.mark.parametrize(
        "phrase",
        [
            "hscaffold --version",
            "uv tool install harness-scaffold=={version}",
            "pipx install harness-scaffold=={version}",
            "ask the person",
            "wait for their answer",
            "install nothing",
        ],
    )
    def test_the_install_skill_names_the_exact_version_and_asks_before_installing(
        self, tmp_path: Path, phrase: str
    ) -> None:
        folder = self._build(tmp_path)

        for tool, plugin in self._plugins(folder).items():
            text = " ".join(self._skills(plugin)[self.INSTALL_SKILL].split())
            assert phrase.format(version=self._version()) in text, tool

    @pytest.mark.parametrize("tool", sorted(MANIFESTS))
    def test_the_check_passes_the_plugin_of_each_tool(self, tmp_path: Path, tool: str) -> None:
        lines = self._check_lines(tmp_path)

        assert any(line.startswith(f"{tool}: passed (own check: ") for line in lines), lines

    def test_the_plugin_passes_the_own_check_of_claude_code_where_it_is_installed(self, tmp_path: Path) -> None:
        lines = self._check_lines(tmp_path)

        if shutil.which("claude") is None:
            pytest.skip("claude is not on PATH, so its own plugin check cannot run.")
        assert "claude-code: passed (own check: passed)" in lines

    def test_building_and_checking_writes_nothing_in_the_repository(self, tmp_path: Path) -> None:
        before = self._status()

        self._check_lines(tmp_path)

        assert self._status() == before
