from __future__ import annotations

import asyncio
import re
import time
from pathlib import Path

import pytest

from hscaffold.core.config.exception import SEHarnessFileMissing
from hscaffold.model.module.setup.step.enums import SetupStepState
from hscaffold.module.setup.generation.generation import SetupGeneration
from hscaffold.module.setup.generation.sequence.exception import SESetupSequenceStepFailed
from hscaffold.module.setup.generation.sequence.state.state import SetupStateFile
from hscaffold.module.setup.generation.step.file.exception import SEStepWriterUnmanagedFile
from tests.e2e.generation.helpers import (
    ENGINE_VERSION,
    generate,
    plain_console,
    require,
    roots,
    tree,
    write_config,
)

UNMANAGED = b"# Mine, not the tool's\n"


class TestOutcomes:
    def refused_generation(self, tmp_path: Path) -> SESetupSequenceStepFailed:
        require("git")
        scope_roots = roots(tmp_path)
        write_config(scope_roots.project, modules=False)
        (scope_roots.project / "CLAUDE.md").write_bytes(UNMANAGED)
        console, _ = plain_console()
        with pytest.raises(SESetupSequenceStepFailed) as raised:
            asyncio.run(SetupGeneration(scope_roots, ENGINE_VERSION, console=console).generate())
        return raised.value

    def test_the_plain_output_has_no_escape_code_and_one_line_at_the_start_and_end_of_each_step(
        self, tmp_path: Path
    ) -> None:
        console, stream = plain_console()
        generate(tmp_path, ["python"], console=console)
        output = stream.getvalue()
        assert "\x1b" not in output
        lines = [line for line in output.splitlines() if re.match(r"step \d+/\d+ ", line)]
        total = int(re.match(r"step \d+/(\d+) ", lines[0]).group(1))  # type: ignore[union-attr]
        for number in range(1, total + 1):
            own = [line for line in lines if line.startswith(f"step {number}/{total} ")]
            assert len([line for line in own if "[>]" in line]) == 1
            assert len([line for line in own if "[>]" not in line]) == 1

    def test_no_question_is_read_while_the_project_is_generated(self, tmp_path: Path) -> None:
        console, stream = plain_console()
        generate(tmp_path, ["python"], console=console)
        assert "?" not in stream.getvalue()
        assert console.probe.stdin is not None
        assert console.probe.stdin.read() == ""

    def test_a_failure_in_the_third_step_leaves_the_first_two_done_and_the_third_failed(self, tmp_path: Path) -> None:
        self.refused_generation(tmp_path)
        state = SetupStateFile().read(tmp_path / "project")
        assert state is not None
        steps = state.ordered_steps()
        assert [step.state for step in steps[:3]] == [SetupStepState.DONE, SetupStepState.DONE, SetupStepState.FAILED]
        assert steps[2].reason is not None
        assert "CLAUDE.md" in steps[2].reason

    def test_a_failure_leaves_no_half_written_file(self, tmp_path: Path) -> None:
        self.refused_generation(tmp_path)
        assert [path for path in tree(tmp_path / "project") if path.endswith(".hscaffold-tmp")] == []

    def test_an_existing_unmanaged_file_makes_the_step_fail_naming_it(self, tmp_path: Path) -> None:
        error = self.refused_generation(tmp_path)
        assert isinstance(error.__cause__, SEStepWriterUnmanagedFile)
        assert "CLAUDE.md" in str(error.__cause__)

    def test_an_existing_unmanaged_file_is_left_unchanged(self, tmp_path: Path) -> None:
        self.refused_generation(tmp_path)
        assert (tmp_path / "project" / "CLAUDE.md").read_bytes() == UNMANAGED

    def test_a_github_project_ends_with_its_workflow_on_the_disk_and_no_skipped_ci_line(self, tmp_path: Path) -> None:
        console, stream = plain_console()
        generated = generate(tmp_path, ["python"], git_host="github", console=console)
        assert (generated.project / ".github" / "workflows" / "ci.yml").is_file()
        assert not [line for line in stream.getvalue().splitlines() if "CI for github" in line and "skipped" in line]

    def test_a_management_tool_without_adapter_is_skipped_and_the_exit_code_is_zero(self, tmp_path: Path) -> None:
        console, stream = plain_console()
        generate(tmp_path, ["python"], git_host="github", management_tool="jira", console=console)
        output = stream.getvalue()
        assert not [line for line in output.splitlines() if "github" in line and "adapter not available yet" in line]
        assert any("jira" in line and "adapter not available yet" in line for line in output.splitlines())

    def test_without_a_harness_file_the_generation_raises_and_the_folder_is_unchanged(self, tmp_path: Path) -> None:
        scope_roots = roots(tmp_path)
        before = tree(scope_roots.project)
        console, stream = plain_console()
        with pytest.raises(SEHarnessFileMissing):
            asyncio.run(SetupGeneration(scope_roots, ENGINE_VERSION, console=console).generate())
        assert tree(scope_roots.project) == before
        assert list(scope_roots.project.iterdir()) == []
        assert stream.getvalue() == ""

    def test_two_generations_in_two_folders_give_the_same_bytes(self, tmp_path: Path) -> None:
        first = generate(tmp_path / "first", ["python"]).project
        second = generate(tmp_path / "second", ["python"]).project
        assert tree(first, exclude=[".git"]) == tree(second, exclude=[".git"])

    def test_a_python_project_with_claude_code_is_generated_in_under_five_seconds(self, tmp_path: Path) -> None:
        require("git")
        scope_roots = roots(tmp_path)
        write_config(scope_roots.project)
        console, _ = plain_console()
        start = time.monotonic()
        asyncio.run(SetupGeneration(scope_roots, ENGINE_VERSION, console=console).generate())
        assert time.monotonic() - start < 5.0
