from __future__ import annotations

import os
import shutil
import subprocess
import tomllib
from pathlib import Path
from typing import Dict

import pytest

from hscaffold.engine.managed.file.template.template import TemplateRenderer
from hscaffold.extension.pack.python.python import PythonPack
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.core.file.template.template import Template


class TestPythonPackGeneratedProject:
    TIMEOUT_S = 900

    def _config(self, name: str = "demo") -> HarnessConfig:
        return HarnessConfig.model_validate(
            {
                "project": {"name": name},
                "languages": ["python"],
                "git": {"host": "github"},
                "project-management": {"tool": "none"},
                "ai-tools": [{"id": "claude-code", "scope": "project"}],
            }
        )

    def _generate(self, tmp_path: Path, pack: PythonPack, toolchain: str, name: str = "demo") -> Path:
        root = tmp_path / "generated"
        config = self._config(name)
        for file in pack.toolchain_skeleton(config, ["."], toolchain):
            target = root / file.target_path
            target.parent.mkdir(parents=True, exist_ok=True)
            renderer = TemplateRenderer(
                [Template(id=file.template, version="1", path=pack.template_path(file.template))]
            )
            renderer.write(file.template, config, target)
        return root

    def _environment(self) -> Dict[str, str]:
        env = dict(os.environ)
        for name in list(env):
            if name in ("VIRTUAL_ENV", "PYTHONPATH", "PYTHONHOME") or name.startswith("PYTEST_"):
                del env[name]
        env["POETRY_VIRTUALENVS_IN_PROJECT"] = "true"
        return env

    @pytest.mark.parametrize("toolchain", ["default", "poetry"])
    def test_the_generated_project_holds_its_files_and_settings(self, tmp_path: Path, toolchain: str) -> None:
        pack = PythonPack()
        skeleton = pack.toolchain_skeleton(self._config(), ["."], toolchain)
        for file in skeleton:
            assert pack.template_path(file.template).is_file()
        root = self._generate(tmp_path, pack, toolchain)
        assert (root / "pyproject.toml").is_file()
        assert (root / "src" / "demo" / "__init__.py").is_file()
        assert (root / "tests" / "test_project.py").is_file()
        data = tomllib.loads((root / "pyproject.toml").read_text(encoding="utf-8"))
        assert data["project"]["name"] == "generated-project"
        assert data["project"]["requires-python"] == ">=3.11"
        assert "ruff" in data["tool"]
        assert "mypy" in data["tool"]
        assert "ini_options" in data["tool"]["pytest"]
        assert ("poetry" in data["tool"]) is (toolchain == "poetry")

    @pytest.mark.timeout(900)
    @pytest.mark.parametrize("toolchain", ["default", "poetry"])
    @pytest.mark.parametrize("name", ["demo", 'My "Shop" \\ Ltd'])
    def test_the_generated_project_passes_its_five_commands(self, tmp_path: Path, toolchain: str, name: str) -> None:
        pack = PythonPack()
        root = self._generate(tmp_path, pack, toolchain, name)
        env = self._environment()
        for command in pack.commands(toolchain):
            program = shutil.which(command.arguments[0])
            if program is None:
                message = f"The program {command.arguments[0]} is not installed."
                if os.environ.get("CI"):
                    pytest.fail(message)
                pytest.skip(message)
            result = subprocess.run(
                [program, *command.arguments[1:]],
                cwd=root / command.working_folder,
                env=env,
                capture_output=True,
                text=True,
                encoding="utf-8",
                timeout=self.TIMEOUT_S,
            )
            assert result.returncode == 0, (
                f"Command {command.arguments} failed.\nstdout:\n{result.stdout}\nstderr:\n{result.stderr}"
            )
