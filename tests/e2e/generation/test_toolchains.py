from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Dict, List

import pytest
import yaml
from pydantic import JsonValue

from hscaffold.extension.pack.python.python import PythonPack
from tests.e2e.generation.helpers import (
    PROJECT_NAME,
    commands_of,
    console_script,
    generate,
    plain_console,
    run_command,
    tree,
)

FAKE_TOKEN = "ghp_" + "abcdefghijklmnopqrstuvwxyzABCDEFGHIJ"
SECRET_WORDS = ("token", "password", "secret")


def keys_of(value: JsonValue) -> List[str]:
    """List every key of nested mappings."""
    if isinstance(value, dict):
        return [str(key) for key in value] + [name for item in value.values() for name in keys_of(item)]
    if isinstance(value, list):
        return [name for item in value for name in keys_of(item)]
    return []


class TestToolchains:
    def assert_passes(self, arguments: List[str], project: Path) -> None:
        result = run_command(arguments, project)
        assert result.returncode == 0, f"{' '.join(arguments)}\n{result.stdout}\n{result.stderr}"

    def test_a_python_project_with_its_default_toolchain_passes_uv_ruff_mypy_and_pytest(self, tmp_path: Path) -> None:
        project = generate(tmp_path, ["python"]).project
        commands = commands_of(PythonPack().commands("default"))
        assert (project / "CLAUDE.md").is_file()
        assert (project / ".hscaffold" / "manifest.json").is_file()
        for name in ("install", "lint", "typecheck", "test"):
            self.assert_passes(commands[name], project)

    def test_a_python_project_with_the_poetry_toolchain_passes_the_poetry_commands(self, tmp_path: Path) -> None:
        project = generate(tmp_path, [{"id": "python", "toolchain": "poetry"}]).project
        commands = commands_of(PythonPack().commands("poetry"))
        assert "poetry" in (project / "pyproject.toml").read_text(encoding="utf-8")
        for name in ("install", "lint", "typecheck", "test"):
            self.assert_passes(commands[name], project)
        assert (project / ".venv").is_dir()

    def test_a_typescript_project_passes_pnpm_install_lint_test_and_build(self, tmp_path: Path) -> None:
        project = generate(tmp_path, ["typescript"]).project
        assert (project / "package.json").is_file()
        for arguments in (
            ["pnpm", "install"],
            ["pnpm", "run", "lint"],
            ["pnpm", "run", "test"],
            ["pnpm", "run", "build"],
        ):
            self.assert_passes(arguments, project)

    def test_hscaffold_doctor_reports_the_generated_project_healthy(self, tmp_path: Path) -> None:
        project = generate(tmp_path, ["python"], git_host="plain").project
        home = tmp_path / "home"
        env = {**os.environ, "HOME": str(home), "USERPROFILE": str(home), "NO_COLOR": "1"}
        result = run_command([console_script("hscaffold"), "doctor"], project, env)
        assert result.returncode == 0, f"{result.stdout}\n{result.stderr}"

    def test_the_manifest_lists_each_managed_file_with_its_hash(self, tmp_path: Path) -> None:
        project = generate(tmp_path, ["python"]).project
        manifest = json.loads((project / ".hscaffold" / "manifest.json").read_text(encoding="utf-8"))
        entries: List[Dict[str, str]] = manifest["files"]
        assert any(entry["path"] == "CLAUDE.md" for entry in entries)
        for entry in entries:
            assert entry["hash"].startswith("sha256:")
            assert (project / entry["path"]).is_file()

    def test_no_credential_of_the_environment_is_written_anywhere(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.setenv("GITHUB_TOKEN", FAKE_TOKEN)
        console, _ = plain_console()
        project = generate(tmp_path, ["python"], management_tool="jira", console=console).project
        for path, content in tree(project).items():
            assert FAKE_TOKEN.encode("utf-8") not in content, path
        data = yaml.safe_load((project / "harness.yaml").read_text(encoding="utf-8"))
        for key in keys_of(data):
            assert not any(word in key.lower() for word in SECRET_WORDS), key
        assert data["project"]["name"] == PROJECT_NAME
