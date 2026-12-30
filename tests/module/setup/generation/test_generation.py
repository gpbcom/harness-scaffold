from __future__ import annotations

import asyncio
import hashlib
import io
import json
from pathlib import Path
from typing import List, Tuple

import pytest

from hscaffold.core.config.exception import SEHarnessFileMissing
from hscaffold.core.config.file import HarnessConfigFile
from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.mode.mode import ModeProbe
from hscaffold.core.terminal.progress.progress import ProgressTracker
from hscaffold.engine.managed.file.key.key import KeyManagedFile
from hscaffold.engine.managed.override.override import OverrideFolder
from hscaffold.extension.adapter.lookup.lookup import AdapterLookup
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.module.lifecycle.root.roots import ScopeRoots
from hscaffold.model.module.setup.step.enums import SetupStepState
from hscaffold.module.setup.generation.generation import SetupGeneration
from hscaffold.module.setup.generation.pack.set import PackSet
from hscaffold.module.setup.generation.sequence.exception import SESetupSequenceStepFailed
from hscaffold.module.setup.generation.sequence.sequence import SetupSequence
from hscaffold.module.setup.generation.sequence.state.state import SetupStateFile
from hscaffold.module.setup.generation.step.performer.performer import StepPerformer

NAME = "demo"
CONFIG_TEXT = (
    "project:\n"
    f"  name: {NAME}\n"
    "languages:\n"
    "- python\n"
    "git:\n"
    "  host: github\n"
    "project-management:\n"
    "  tool: none\n"
    "ai-tools:\n"
    "- id: claude-code\n"
    "  scope: project\n"
)
MODULES_OFF = "modules:\n  tickets: false\n  specs: false\n  board: false\n  rules: false\n  qa: false\n"


class TestSetupGeneration:
    @pytest.fixture
    def roots(self, tmp_path: Path) -> ScopeRoots:
        return ScopeRoots(project=tmp_path / "project", home=tmp_path / "home")

    @pytest.fixture
    def output(self) -> io.StringIO:
        return io.StringIO()

    def generation(self, roots: ScopeRoots, output: io.StringIO) -> SetupGeneration:
        console = TerminalConsole(probe=ModeProbe(environment={"NO_COLOR": "1"}, stdout=output))
        return SetupGeneration(roots, engine_version="1.2.3", console=console)

    def write_config(self, roots: ScopeRoots, text: str = CONFIG_TEXT) -> HarnessConfig:
        roots.project.mkdir(parents=True, exist_ok=True)
        (roots.project / "harness.yaml").write_text(text, encoding="utf-8")
        return HarnessConfigFile().load(roots.project / "harness.yaml")

    def test_a_confirmed_summary_generates_the_project(self, roots: ScopeRoots, output: io.StringIO) -> None:
        self.write_config(roots)
        code = asyncio.run(self.generation(roots, output).generate())
        assert code == ExitCode.SUCCESS
        project = roots.project
        assert (project / ".git").exists()
        assert (project / "pyproject.toml").is_file()
        assert (project / "CLAUDE.md").is_file()
        assert not (project / ".hscaffold" / "setup.json").exists()

    def test_the_manifest_lists_every_written_file_with_its_hash(self, roots: ScopeRoots, output: io.StringIO) -> None:
        self.write_config(roots)
        asyncio.run(self.generation(roots, output).generate())
        manifest = json.loads((roots.project / ".hscaffold" / "manifest.json").read_text(encoding="utf-8"))
        entries = {entry["path"]: entry for entry in manifest["files"]}
        assert "CLAUDE.md" in entries
        assert "pyproject.toml" in entries
        for path, entry in entries.items():
            content = (roots.project / path).read_bytes()
            if "keys" in entry:
                part = KeyManagedFile().part(path, content)
                assert entry["hash"] == KeyManagedFile().digest(part)
                assert entry["keys"] == [key.model_dump(mode="json") for key in KeyManagedFile().keys(part)]
            else:
                assert entry["hash"] == f"sha256:{hashlib.sha256(content).hexdigest()}"

    def test_the_plain_output_follows_the_generation_from_start_to_finish(
        self, roots: ScopeRoots, output: io.StringIO
    ) -> None:
        config = self.write_config(roots)
        asyncio.run(self.generation(roots, output).generate())
        text = output.getvalue()
        lines = [line for line in text.splitlines() if line.strip()]
        assert "\x1b" not in text
        assert lines[0].lstrip().startswith(f"init: Generating {NAME}")
        assert f"Setup finished: {NAME}" in text
        for step in SetupSequence(roots.project).steps(config):
            assert len([line for line in lines if step.title in line]) >= 2, step.id
        assert "module not available yet" in text
        assert not [line for line in lines if "CI for github" in line and "skipped" in line.lower()]
        assert (roots.project / ".github" / "workflows" / "ci.yml").is_file()

    def test_a_project_management_tool_without_an_adapter_is_listed_on_the_done_screen(
        self, roots: ScopeRoots, output: io.StringIO
    ) -> None:
        self.write_config(roots, CONFIG_TEXT.replace("tool: none", "tool: github-projects"))
        code = asyncio.run(self.generation(roots, output).generate())
        assert code == ExitCode.SUCCESS
        assert "github-projects: adapter not available yet." in output.getvalue()

    def test_a_missing_harness_file_raises_and_writes_nothing(self, roots: ScopeRoots, output: io.StringIO) -> None:
        roots.project.mkdir(parents=True)
        with pytest.raises(SEHarnessFileMissing):
            asyncio.run(self.generation(roots, output).generate())
        assert list(roots.project.iterdir()) == []
        assert output.getvalue() == ""

    def test_a_step_that_fails_is_recorded_and_leaves_the_existing_file_alone(
        self, roots: ScopeRoots, output: io.StringIO
    ) -> None:
        self.write_config(roots, CONFIG_TEXT + MODULES_OFF)
        existing = roots.project / "CLAUDE.md"
        existing.write_bytes(b"my own notes\n")
        with pytest.raises(SESetupSequenceStepFailed):
            asyncio.run(self.generation(roots, output).generate())
        state = SetupStateFile().read(roots.project)
        assert state is not None
        by_id = {step.id: step for step in state.ordered_steps()}
        assert by_id["git-init"].state == SetupStepState.DONE
        assert by_id["skeleton:python"].state == SetupStepState.DONE
        failed = by_id["harness:claude-code:project"]
        assert failed.state == SetupStepState.FAILED
        assert failed.reason is not None
        assert "CLAUDE.md" in failed.reason
        assert existing.read_bytes() == b"my own notes\n"
        assert [path for path in roots.project.rglob("*") if ".hscaffold-tmp" in path.name] == []

    def test_a_verification_problem_ends_with_a_failure_and_keeps_the_files(
        self, roots: ScopeRoots, output: io.StringIO
    ) -> None:
        self.write_config(roots)
        orphan = roots.project / OverrideFolder.DEFAULT_FOLDER / "orphan.md"
        orphan.parent.mkdir(parents=True)
        orphan.write_text("nothing targets this\n", encoding="utf-8")
        code = asyncio.run(self.generation(roots, output).generate())
        assert code == ExitCode.FAILURE
        assert "Setup finished with problems" in output.getvalue()
        assert (roots.project / "CLAUDE.md").is_file()
        assert (roots.project / "pyproject.toml").is_file()

    def test_the_next_commands_join_the_install_and_test_lines_of_each_pack(
        self, roots: ScopeRoots, output: io.StringIO
    ) -> None:
        config = self.write_config(roots)
        rows: List[Tuple[str, str]] = self.generation(roots, output).next_commands(config)
        pack = PackSet().packs(config)[0]
        assert rows == [("uv sync && uv run pytest", f"check the {pack.describe().name} skeleton")]

    def test_finish_shows_the_done_screen_and_returns_its_exit_code(
        self, roots: ScopeRoots, output: io.StringIO
    ) -> None:
        config = self.write_config(roots)
        generation = self.generation(roots, output)
        performer = StepPerformer(
            config, roots, "1.2.3", ProgressTracker(generation.console, 1, generation.clock), PackSet(), AdapterLookup()
        )
        assert generation.finish(config, performer, generation.clock(), []) == ExitCode.SUCCESS
        assert f"Setup finished: {NAME}" in output.getvalue()
        assert generation.finish(config, performer, generation.clock(), [("check", "a problem")]) == ExitCode.FAILURE
        assert "Setup finished with problems" in output.getvalue()
