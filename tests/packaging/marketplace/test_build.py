from __future__ import annotations

import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tomllib
from pathlib import Path
from typing import Dict, List, Optional

import pytest
from pydantic import JsonValue


class TestMarketplaceBuild:
    """Build the marketplace bundle as the release does, from the repository's real inputs."""

    ROOT = Path(__file__).resolve().parents[3]
    MARKETPLACE = ROOT / "packaging" / "marketplaces"
    PLUGIN_SCRIPT = MARKETPLACE / "plugin.py"
    CHECK_SCRIPT = MARKETPLACE / "check.py"
    SOURCE_FOLDER = ROOT / "src" / "hscaffold"
    COMMAND_FOLDER = SOURCE_FOLDER / "conf" / "templates" / "adapter" / "ai" / "command"
    MARKETPLACE_NAMES = re.compile(r"(?:packaging|build)\W+marketplaces")
    CATALOGUE = ".claude-plugin/marketplace.json"
    MANIFESTS = (".claude-plugin/plugin.json", "plugin.json")
    MCP_FILES = (".mcp.json", "mcp.json")
    SKILLS = ("hscaffold-install", "hscaffold-setup")
    ENGINE_FILES = (
        "__init__.py",
        "core/__init__.py",
        "core/packaging/__init__.py",
        "core/packaging/download/__init__.py",
        "core/packaging/download/download.py",
        "core/packaging/download/factory/__init__.py",
        "core/packaging/download/factory/factory.py",
        "core/packaging/process/__init__.py",
        "core/packaging/process/factory/__init__.py",
        "core/packaging/process/factory/factory.py",
        "core/packaging/process/process.py",
        "core/runnable/__init__.py",
        "core/runnable/asynchronous.py",
        "core/runnable/base.py",
        "core/runnable/factory/__init__.py",
        "core/runnable/factory/factory.py",
        "core/runnable/synchronous.py",
    )
    TREE = (
        ".claude-plugin/marketplace.json",
        "hscaffold/.claude-plugin/plugin.json",
        "hscaffold/.mcp.json",
        "hscaffold/mcp.json",
        "hscaffold/plugin.json",
        "hscaffold/skills/hscaffold-install/SKILL.md",
        "hscaffold/skills/hscaffold-install/scripts/wheel.json",
        "hscaffold/skills/hscaffold-install/scripts/wheel.py",
        "hscaffold/skills/hscaffold-setup/SKILL.md",
        *[f"hscaffold/skills/hscaffold-install/scripts/hscaffold/{file}" for file in ENGINE_FILES],
    )
    TIMEOUT_S = 180

    def _version(self) -> str:
        """Read the engine's version from the project file."""
        project = tomllib.loads((self.ROOT / "pyproject.toml").read_text(encoding="utf-8"))["project"]
        return str(project["version"])

    def _wheel(self) -> str:
        """Give the name of the engine's wheel of that version."""
        return f"harness_scaffold-{self._version()}-py3-none-any.whl"

    def _checksum(self) -> str:
        """Give the checksum the stand-in release lists for the wheel."""
        return hashlib.sha256(self._wheel().encode("utf-8")).hexdigest()

    def _checksums(self, tmp_path: Path) -> Path:
        """Write a stand-in SHA256SUMS that holds the line of the wheel."""
        path = tmp_path / "SHA256SUMS"
        other = hashlib.sha256(b"another artefact").hexdigest()
        lines = f"{other}  another-artefact.tar.gz\n{self._checksum()}  {self._wheel()}\n"
        path.write_text(lines, encoding="utf-8")
        return path

    def _run(self, script: Path, folder: Path, checksums: Path) -> subprocess.CompletedProcess[str]:
        """Run one script of the release from the repository root, building into the folder."""
        env = {key: value for key, value in os.environ.items() if not key.startswith("HSCAFFOLD_")}
        env["HSCAFFOLD_MARKETPLACE_FOLDER"] = str(folder)
        env["HSCAFFOLD_CHECKSUMS"] = str(checksums)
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
        """Build the bundle and give the folder that holds it."""
        folder = tmp_path / "marketplaces"
        built = self._run(self.PLUGIN_SCRIPT, folder, self._checksums(tmp_path))
        assert built.returncode == 0, built.stdout + built.stderr
        return folder

    def _check_lines(self, tmp_path: Path) -> List[str]:
        """Build, check, and give the lines the check printed once it passed."""
        folder = self._build(tmp_path)
        checked = self._run(self.CHECK_SCRIPT, folder, self._checksums(tmp_path))
        assert checked.returncode == 0, checked.stdout + checked.stderr
        return checked.stdout.splitlines()

    def _json(self, path: Path) -> Dict[str, JsonValue]:
        """Read one JSON file of the bundle."""
        document: Dict[str, JsonValue] = json.loads(path.read_text(encoding="utf-8"))
        return document

    def _skill(self, folder: Path, name: str) -> str:
        """Give the text of one skill of the plugin, its whitespace collapsed."""
        text = (folder / "hscaffold" / "skills" / name / "SKILL.md").read_text(encoding="utf-8")
        return " ".join(text.split())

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

    def test_the_bundle_holds_exactly_the_pinned_tree(self, tmp_path: Path) -> None:
        folder = self._build(tmp_path)

        files = sorted(path.relative_to(folder).as_posix() for path in folder.rglob("*") if path.is_file())

        assert files == sorted(self.TREE)

    def test_the_bundle_carries_the_install_script_of_the_repository_unchanged(self, tmp_path: Path) -> None:
        folder = self._build(tmp_path)

        copied = folder / "hscaffold" / "skills" / "hscaffold-install" / "scripts" / "wheel.py"

        assert copied.read_bytes() == (self.MARKETPLACE / "wheel.py").read_bytes()

    def test_the_bundle_carries_the_engine_files_of_the_repository_unchanged(self, tmp_path: Path) -> None:
        folder = self._build(tmp_path)

        carried = folder / "hscaffold" / "skills" / "hscaffold-install" / "scripts" / "hscaffold"

        for file in self.ENGINE_FILES:
            assert (carried / file).read_bytes() == (self.SOURCE_FOLDER / file).read_bytes(), file

    def test_the_catalogue_lists_the_one_plugin_at_the_version_of_the_engine(self, tmp_path: Path) -> None:
        folder = self._build(tmp_path)

        plugins = self._json(folder / self.CATALOGUE)["plugins"]

        assert isinstance(plugins, list)
        assert len(plugins) == 1
        entry = plugins[0]
        assert isinstance(entry, dict)
        assert (entry["name"], entry["source"], entry["version"]) == ("hscaffold", "./hscaffold", self._version())

    @pytest.mark.parametrize("manifest", MANIFESTS)
    def test_each_manifest_carries_the_version_of_the_engine(self, tmp_path: Path, manifest: str) -> None:
        folder = self._build(tmp_path)

        document = self._json(folder / "hscaffold" / manifest)

        assert (document["name"], document["version"]) == ("hscaffold", self._version())

    def test_the_root_manifest_names_the_setup_skill_as_the_onboarding_skill(self, tmp_path: Path) -> None:
        folder = self._build(tmp_path)

        extensions = self._json(folder / "hscaffold" / "plugin.json")["extensions"]

        assert isinstance(extensions, dict)
        openai = extensions["com.openai"]
        assert isinstance(openai, dict)
        assert openai["onboardingSkill"] == "skills/hscaffold-setup/SKILL.md"

    @pytest.mark.parametrize("mcp_file", MCP_FILES)
    def test_each_mcp_file_declares_only_the_read_only_server_with_no_environment(
        self, tmp_path: Path, mcp_file: str
    ) -> None:
        folder = self._build(tmp_path)

        servers = self._json(folder / "hscaffold" / mcp_file)["mcpServers"]

        assert servers == {"hscaffold": {"command": "hscaffold", "args": ["mcp", "serve"]}}

    def test_the_bundle_holds_no_hooks_and_no_bin_folder(self, tmp_path: Path) -> None:
        folder = self._build(tmp_path)

        forbidden = [path for path in folder.rglob("*") if path.name in ("hooks", "hooks.json", "bin")]

        assert forbidden == []

    def test_the_plugin_holds_the_two_skills_and_no_command_skill(self, tmp_path: Path) -> None:
        commands = {path.stem for path in self.COMMAND_FOLDER.glob("*.md")}
        assert commands
        folder = self._build(tmp_path)

        skills = sorted(path.name for path in (folder / "hscaffold" / "skills").iterdir())

        assert skills == sorted(self.SKILLS)
        assert commands.isdisjoint(skills)

    def test_the_install_skill_and_its_settings_carry_the_checksum_of_the_release(self, tmp_path: Path) -> None:
        folder = self._build(tmp_path)
        settings = folder / "hscaffold" / "skills" / "hscaffold-install" / "scripts" / "wheel.json"

        text = self._skill(folder, "hscaffold-install")

        assert self._checksum() in text
        assert self._json(settings)["sha256"] == self._checksum()
        assert self._json(settings)["wheel"] == self._wheel()
        assert self._json(settings)["version"] == self._version()

    @pytest.mark.parametrize("tool", ["claude-code", "codex"])
    def test_the_check_passes_the_bundle_for_each_tool(self, tmp_path: Path, tool: str) -> None:
        lines = self._check_lines(tmp_path)

        assert any(line.startswith(f"{tool}: passed (own check: ") for line in lines), lines

    def test_the_plugin_passes_the_own_check_of_claude_code_where_it_is_installed(self, tmp_path: Path) -> None:
        claude: Optional[str] = shutil.which("claude")
        if claude is None:
            pytest.skip("claude is not on PATH, so its own plugin check cannot run.")

        lines = self._check_lines(tmp_path)

        assert "claude-code: passed (own check: passed)" in lines

    def test_a_build_without_a_checksums_file_is_refused(self, tmp_path: Path) -> None:
        built = self._run(self.PLUGIN_SCRIPT, tmp_path / "marketplaces", tmp_path / "absent")

        assert built.returncode == 1, built.stdout + built.stderr

    def test_building_and_checking_writes_nothing_in_the_repository(self, tmp_path: Path) -> None:
        before = self._status()

        self._check_lines(tmp_path)

        assert self._status() == before

    def test_no_module_of_the_engine_names_the_bundle_so_other_channels_are_unchanged(self) -> None:
        modules = sorted(self.SOURCE_FOLDER.rglob("*.py"))
        assert modules

        naming = [
            path.relative_to(self.ROOT).as_posix()
            for path in modules
            if self.MARKETPLACE_NAMES.search(path.read_text(encoding="utf-8"))
        ]

        assert naming == []
