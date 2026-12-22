from __future__ import annotations

import asyncio
import io
import json
from pathlib import Path
from typing import Dict, List

import pytest
from pydantic import JsonValue

from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.mode.mode import ModeProbe
from hscaffold.core.terminal.progress.progress import ProgressTracker
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.module.lifecycle.root.roots import ScopeRoots
from hscaffold.model.module.setup.step.step import SetupStep
from hscaffold.module.setup.generation.step.performer.performer import StepPerformer

FORMS = [
    ".github/ISSUE_TEMPLATE/bug-report.yml",
    ".github/ISSUE_TEMPLATE/config.yml",
    ".github/ISSUE_TEMPLATE/feature-request.yml",
]


class TestPerformerIssueForms:
    @pytest.fixture
    def project(self, tmp_path: Path) -> Path:
        folder = tmp_path / "project"
        folder.mkdir()
        return folder

    def _git(self, host: str) -> Dict[str, JsonValue]:
        git: Dict[str, JsonValue] = {"host": host, "repository": "acme/demo"}
        if host == "github":
            git["site"] = "https://github.com"
        return git

    def performer_for(self, tmp_path: Path, host: str) -> StepPerformer:
        config = HarnessConfig.model_validate(
            {
                "project": {"name": "demo"},
                "languages": ["python"],
                "git": self._git(host),
                "project-management": {"tool": "none"},
                "ai-tools": [{"id": "claude-code", "scope": "project"}],
            }
        )
        roots = ScopeRoots(project=tmp_path / "project", home=tmp_path / "home")
        console = TerminalConsole(probe=ModeProbe(environment={"NO_COLOR": "1"}, stdout=io.StringIO()))
        return StepPerformer(config, roots, "0.1.0", ProgressTracker(console, total_steps=6))

    def ci_step(self, host: str) -> SetupStep:
        return SetupStep.model_validate(
            {"id": f"ci:{host}", "title": f"CI for {host}", "order": 4, "state": "pending", "files": []}
        )

    def listed(self, project: Path) -> List[str]:
        manifest = json.loads((project / ".hscaffold" / "manifest.json").read_text(encoding="utf-8"))
        return [entry["path"] for entry in manifest["files"]]

    def test_the_ci_step_of_a_github_project_writes_the_forms_beside_the_pipeline(
        self, tmp_path: Path, project: Path
    ) -> None:
        reason = asyncio.run(self.performer_for(tmp_path, "github").perform(self.ci_step("github"), project))

        assert reason is None
        assert (project / ".github" / "workflows" / "ci.yml").is_file()
        for form in FORMS:
            assert (project / form).is_file()

    def test_the_manifest_lists_the_forms_with_the_pipeline(self, tmp_path: Path, project: Path) -> None:
        asyncio.run(self.performer_for(tmp_path, "github").perform(self.ci_step("github"), project))

        listed = self.listed(project)
        assert ".github/workflows/ci.yml" in listed
        for form in FORMS:
            assert form in listed

    def test_the_ci_step_of_a_plain_project_writes_no_form(self, tmp_path: Path, project: Path) -> None:
        asyncio.run(self.performer_for(tmp_path, "plain").perform(self.ci_step("plain"), project))

        assert not (project / ".github").exists()
