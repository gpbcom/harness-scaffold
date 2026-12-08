from __future__ import annotations

import json
import os
import shutil
from pathlib import Path
from typing import List

import pytest

from hscaffold.models.config.harness_config.harness_config import HarnessConfig
from tests.packs.typescript.generated_projects.generated_project import GeneratedProject


class TestGeneratedProject:
    STEP_TIMEOUT_S = 1200

    def _config(self) -> HarnessConfig:
        return HarnessConfig.model_validate(
            {
                "project": {"name": "demo"},
                "languages": ["typescript"],
                "git": {"host": "github"},
                "project-management": {"tool": "none"},
                "ai-tools": [{"id": "claude-code", "scope": "project"}],
            }
        )

    def test_the_default_project_holds_its_files_and_dependencies(self, tmp_path: Path) -> None:
        project = GeneratedProject(tmp_path, "default")
        project.write(self._config())
        for name in (
            "index.html",
            "vite.config.ts",
            "src/main.ts",
            "eslint.config.js",
            ".prettierrc.json",
            "vitest.config.ts",
            "playwright.config.ts",
            "e2e/app.spec.ts",
        ):
            assert (tmp_path / name).is_file(), name
        data = json.loads((tmp_path / "package.json").read_text(encoding="utf-8"))
        for dependency in ("vite", "eslint", "prettier", "vitest", "@playwright/test"):
            assert dependency in data["devDependencies"], dependency

    @pytest.mark.timeout(1800)
    @pytest.mark.parametrize("toolchain", ["default", "npm", "jest"])
    def test_the_generated_project_passes_its_commands_and_its_playwright_test(
        self, tmp_path: Path, toolchain: str
    ) -> None:
        if os.environ.get("HSCAFFOLD_NODE_PROJECTS") != "1":
            pytest.skip("Set HSCAFFOLD_NODE_PROJECTS=1 to run the generated TypeScript projects.")
        tools = ["node", "npm", "npx"] if toolchain == "npm" else ["node", "pnpm"]
        for tool in tools:
            if shutil.which(tool) is None:
                pytest.fail(f"The tool {tool} is not installed.")
        manager = "npm" if toolchain == "npm" else "pnpm"
        launcher = ["npx"] if toolchain == "npm" else ["pnpm", "exec"]
        project = GeneratedProject(tmp_path, toolchain)
        project.write(self._config())
        test_command = project.command("test")
        steps: List[List[str]] = [
            project.command("install"),
            project.command("format"),
            project.command("lint"),
            project.command("typecheck"),
            test_command,
            [manager, "run", "build"],
            [*launcher, "playwright", "install", "chromium"],
            project.command("e2e"),
        ]
        test_output = ""
        for step in steps:
            result = project.run(step, self.STEP_TIMEOUT_S)
            assert result.returncode == 0, (
                f"Command {step} failed.\nstdout:\n{result.stdout[-4000:]}\nstderr:\n{result.stderr[-4000:]}"
            )
            if step is test_command:
                test_output = (result.stdout + result.stderr).lower()
        if toolchain == "jest":
            assert "jest" in test_output
            assert "vitest" not in test_output
        else:
            assert "vitest" in test_output
