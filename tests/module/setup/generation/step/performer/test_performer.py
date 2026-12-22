from __future__ import annotations

import asyncio
import io
import json
from pathlib import Path
from typing import List, Optional

import pytest

from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.mode.mode import ModeProbe
from hscaffold.core.terminal.progress.progress import ProgressTracker
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.module.lifecycle.root.roots import ScopeRoots
from hscaffold.model.module.setup.step.step import SetupStep
from hscaffold.module.setup.generation.step.file.exception import SEStepWriterUnmanagedFile
from hscaffold.module.setup.generation.step.performer.performer import StepPerformer

ENGINE_VERSION = "0.1.0"
HARNESS_TITLE = "Write the Claude Code files"


def a_step(step_id: str, title: str, order: int) -> SetupStep:
    return SetupStep.model_validate({"id": step_id, "title": title, "order": order, "state": "pending", "files": []})


class TestStepPerformer:
    @pytest.fixture
    def output(self) -> io.StringIO:
        return io.StringIO()

    @pytest.fixture
    def project(self, tmp_path: Path) -> Path:
        folder = tmp_path / "project"
        folder.mkdir()
        return folder

    def performer_for(self, tmp_path: Path, output: io.StringIO, host: str) -> StepPerformer:
        config = HarnessConfig.model_validate(
            {
                "project": {"name": "demo"},
                "languages": ["python"],
                "git": {"host": host},
                "project-management": {"tool": "none"},
                "ai-tools": [{"id": "claude-code", "scope": "project"}],
            }
        )
        roots = ScopeRoots(project=tmp_path / "project", home=tmp_path / "home")
        console = TerminalConsole(probe=ModeProbe(environment={"NO_COLOR": "1"}, stdout=output))
        tracker = ProgressTracker(console, total_steps=6)
        return StepPerformer(config, roots, ENGINE_VERSION, tracker)

    @pytest.fixture
    def performer(self, tmp_path: Path, output: io.StringIO) -> StepPerformer:
        return self.performer_for(tmp_path, output, "github")

    @pytest.fixture
    def plain_performer(self, tmp_path: Path, output: io.StringIO) -> StepPerformer:
        return self.performer_for(tmp_path, output, "plain")

    def listed(self, project: Path) -> List[str]:
        manifest = json.loads((project / ".hscaffold" / "manifest.json").read_text(encoding="utf-8"))
        return [entry["path"] for entry in manifest["files"]]

    def test_git_init_on_an_empty_folder_creates_the_repository(self, performer: StepPerformer, project: Path) -> None:
        reason: Optional[str] = asyncio.run(performer.perform(a_step("git-init", "Initialise Git", 1), project))

        assert reason is None
        assert (project / ".git").is_dir()

    def test_the_skeleton_step_writes_the_pack_files_and_lists_them(
        self, performer: StepPerformer, project: Path
    ) -> None:
        reason = asyncio.run(performer.perform(a_step("skeleton:python", "Write the Python skeleton", 2), project))

        listed = self.listed(project)
        assert reason is None
        assert listed
        assert performer.written == len(listed)
        assert all((project / path).is_file() for path in listed)

    def test_the_harness_step_writes_claude_md_and_lists_it(self, performer: StepPerformer, project: Path) -> None:
        reason = asyncio.run(performer.perform(a_step("harness:claude-code:project", HARNESS_TITLE, 3), project))

        assert reason is None
        assert (project / "CLAUDE.md").is_file()
        assert "CLAUDE.md" in self.listed(project)
        assert performer.written >= 1

    def test_a_step_not_built_yet_is_skipped_with_its_reason(self, performer: StepPerformer, project: Path) -> None:
        step = a_step("module:tickets", "Not built yet", 4)

        assert asyncio.run(performer.perform(step, project)) == "module not available yet"
        assert performer.skipped == [("Not built yet", "module not available yet")]

    def test_the_ci_step_of_a_github_project_is_done_and_writes_the_workflow(
        self, performer: StepPerformer, project: Path
    ) -> None:
        reason = asyncio.run(performer.perform(a_step("ci:github", "CI for github", 4), project))

        assert reason is None
        assert (project / ".github" / "workflows" / "ci.yml").is_file()
        assert performer.written == 1 + len(list((project / ".github" / "ISSUE_TEMPLATE").glob("*.yml")))
        assert performer.skipped == []

    def test_the_issue_forms_of_a_github_project_are_listed_in_the_manifest(
        self, performer: StepPerformer, project: Path
    ) -> None:
        asyncio.run(performer.perform(a_step("ci:github", "CI for github", 4), project))

        manifest = json.loads((project / ".hscaffold" / "manifest.json").read_text(encoding="utf-8"))
        paths = [entry["path"] for entry in manifest["files"]]
        forms = [path for path in paths if path.startswith(".github/ISSUE_TEMPLATE/")]
        assert forms
        assert all((project / path).is_file() for path in forms)

    def test_the_ci_file_is_listed_in_the_manifest_with_the_tool_github_and_the_kind_ci(
        self, performer: StepPerformer, project: Path
    ) -> None:
        asyncio.run(performer.perform(a_step("ci:github", "CI for github", 4), project))

        manifest = json.loads((project / ".hscaffold" / "manifest.json").read_text(encoding="utf-8"))
        entries = {entry["path"]: entry for entry in manifest["files"]}
        assert entries[".github/workflows/ci.yml"]["tool"] == "github"
        assert entries[".github/workflows/ci.yml"]["kind"] == "ci"

    def test_the_ci_step_of_a_plain_project_writes_no_file_and_is_skipped_with_its_reason(
        self, plain_performer: StepPerformer, project: Path
    ) -> None:
        step = a_step("ci:plain", "CI for plain", 4)

        reason = asyncio.run(plain_performer.perform(step, project))

        assert reason == StepPerformer.NO_PIPELINE
        assert reason == "no pipeline for this Git host"
        assert plain_performer.skipped == [("CI for plain", StepPerformer.NO_PIPELINE)]
        assert plain_performer.written == 0
        assert not (project / ".github").exists()

    def test_an_unmanaged_workflow_is_refused_and_left_unchanged(self, performer: StepPerformer, project: Path) -> None:
        workflow = project / ".github" / "workflows" / "ci.yml"
        workflow.parent.mkdir(parents=True)
        workflow.write_bytes(b"mine: true\n")

        with pytest.raises(SEStepWriterUnmanagedFile):
            asyncio.run(performer.perform(a_step("ci:github", "CI for github", 4), project))

        assert workflow.read_bytes() == b"mine: true\n"

    def test_the_verify_step_after_the_others_sets_the_diagnostic(
        self, performer: StepPerformer, project: Path
    ) -> None:
        asyncio.run(performer.perform(a_step("git-init", "Initialise Git", 1), project))
        asyncio.run(performer.perform(a_step("skeleton:python", "Write the Python skeleton", 2), project))
        asyncio.run(performer.perform(a_step("harness:claude-code:project", HARNESS_TITLE, 3), project))
        asyncio.run(performer.perform(a_step("module:tickets", "Add the tickets module", 4), project))
        asyncio.run(performer.perform(a_step("ci:github", "Add the GitHub CI", 5), project))

        reason = asyncio.run(performer.perform(a_step("verify", "Verify the setup", 6), project))

        assert reason is None
        assert performer.diagnostic is not None
        assert len(performer.skipped) == 1
        assert (project / ".github" / "workflows" / "ci.yml").is_file()

    def test_an_unmanaged_claude_md_is_refused_and_left_unchanged(
        self, performer: StepPerformer, project: Path
    ) -> None:
        (project / "CLAUDE.md").write_bytes(b"mine\n")

        with pytest.raises(SEStepWriterUnmanagedFile):
            asyncio.run(performer.perform(a_step("harness:claude-code:project", HARNESS_TITLE, 3), project))

        assert (project / "CLAUDE.md").read_bytes() == b"mine\n"

    def test_the_plain_output_has_a_start_and_an_end_line_per_step(
        self, performer: StepPerformer, project: Path, output: io.StringIO
    ) -> None:
        asyncio.run(performer.perform(a_step("git-init", "Initialise Git", 1), project))
        asyncio.run(performer.perform(a_step("module:tickets", "Add the tickets module", 2), project))

        text = output.getvalue()
        for title, state in (("Initialise Git", "done"), ("Add the tickets module", "skipped")):
            lines = [line for line in text.splitlines() if title in line]
            assert len(lines) >= 2
            assert all("step" in line.lower() for line in lines)
            assert state in lines[-1].lower()
        assert "\x1b" not in text

    def test_a_failing_step_ends_its_bar_as_failed(
        self, performer: StepPerformer, project: Path, output: io.StringIO
    ) -> None:
        (project / "CLAUDE.md").write_bytes(b"mine\n")

        with pytest.raises(SEStepWriterUnmanagedFile):
            asyncio.run(performer.perform(a_step("harness:claude-code:project", HARNESS_TITLE, 3), project))

        assert "failed" in output.getvalue().lower()
