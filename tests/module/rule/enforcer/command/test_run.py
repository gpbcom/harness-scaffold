from __future__ import annotations

import asyncio
import sys
from pathlib import Path
from typing import Dict, List

import pytest

from hscaffold.model.engine.orchestrator.run.command.result.result import FixedCommandResult
from hscaffold.module.rule.enforcer.command.run import EnforcerCommandRun
from hscaffold.module.rule.exception import SERuleEnforcerRunError


def a_tool(folder: Path, source: str) -> List[str]:
    script = folder / "tool.py"
    script.write_text(source, encoding="utf-8")
    return [sys.executable, script.as_posix()]


class TestEnforcerCommandRun:
    def test_a_tool_that_exits_with_zero_gives_its_result(self, tmp_path: Path) -> None:
        arguments = a_tool(tmp_path, "print('fine')\n")
        run = EnforcerCommandRun(arguments, tmp_path, {})

        asyncio.run(run.execute())

        assert isinstance(run.result, FixedCommandResult)
        assert run.result.exit_code == 0
        assert run.result.argv == arguments
        assert run.result.output.strip() == "fine"

    @pytest.mark.parametrize("code", [1, 2, 42])
    def test_a_non_zero_exit_code_is_kept_without_raising(self, tmp_path: Path, code: int) -> None:
        run = EnforcerCommandRun(a_tool(tmp_path, f"import sys\nsys.exit({code})\n"), tmp_path, {})

        asyncio.run(run.execute())

        assert run.result is not None
        assert run.result.exit_code == code

    def test_stdout_is_captured_and_stderr_is_not(self, tmp_path: Path) -> None:
        source = "import sys\nprint('to-out')\nprint('to-err', file=sys.stderr)\n"
        run = EnforcerCommandRun(a_tool(tmp_path, source), tmp_path, {})

        asyncio.run(run.execute())

        assert run.result is not None
        assert "to-out" in run.result.output
        assert "to-err" not in run.result.output

    def test_the_environment_variable_is_seen_by_the_child(self, tmp_path: Path) -> None:
        source = "import os\nprint(os.environ.get('HSCAFFOLD_TEST_VALUE'))\n"
        environment: Dict[str, str] = {"HSCAFFOLD_TEST_VALUE": "seen-by-child"}
        run = EnforcerCommandRun(a_tool(tmp_path, source), tmp_path, environment)

        asyncio.run(run.execute())

        assert run.result is not None
        assert run.result.output.strip() == "seen-by-child"

    def test_the_child_runs_in_the_folder_given(self, tmp_path: Path) -> None:
        folder = tmp_path / "work"
        folder.mkdir()
        arguments = a_tool(tmp_path, "import os\nprint(os.getcwd())\n")
        run = EnforcerCommandRun(arguments, folder, {})

        asyncio.run(run.execute())

        assert run.result is not None
        assert Path(run.result.output.strip()).resolve() == folder.resolve()

    def test_an_unknown_executable_is_refused(self, tmp_path: Path) -> None:
        run = EnforcerCommandRun(["no-such-tool-hscaffold-xyz"], tmp_path, {})

        with pytest.raises(SERuleEnforcerRunError):
            asyncio.run(run.initialize())

    def test_an_empty_argument_list_is_refused(self, tmp_path: Path) -> None:
        run = EnforcerCommandRun([], tmp_path, {})

        with pytest.raises(SERuleEnforcerRunError):
            asyncio.run(run.initialize())

    def test_a_missing_folder_is_refused(self, tmp_path: Path) -> None:
        run = EnforcerCommandRun([sys.executable, "-c", "pass"], tmp_path / "missing", {})

        with pytest.raises(SERuleEnforcerRunError):
            asyncio.run(run.initialize())

    def test_a_run_not_initialised_has_no_result(self, tmp_path: Path) -> None:
        run = EnforcerCommandRun([sys.executable, "-c", "pass"], tmp_path, {})

        assert run.result is None
        assert run.process is None
        assert run.executable is None

    def test_close_is_safe_when_nothing_started(self, tmp_path: Path) -> None:
        run = EnforcerCommandRun([sys.executable, "-c", "pass"], tmp_path, {})

        asyncio.run(run.close())

        assert run.result is None
