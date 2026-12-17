from __future__ import annotations

# Standard library imports
import asyncio
import sys
from pathlib import Path
from typing import List, Optional

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.runnable.asynchronous import AsyncRunnable
from hscaffold.engine.orchestrator.run.command.command import FixedCommand
from hscaffold.engine.orchestrator.run.command.exception import SEFixedCommandUnstartable
from hscaffold.engine.orchestrator.run.command.factory.factory import FixedCommandFactory
from hscaffold.model.engine.orchestrator.run.command.enums import FixedCommandStatus


class TestFixedCommand:
    def _command(self, argv: List[str], cwd: Path) -> FixedCommand:
        return FixedCommandFactory(argv, cwd).create()

    def test_exit_zero_gives_done_with_the_printed_text(self, tmp_path: Path) -> None:
        command = self._command([sys.executable, "-c", "print('hello')"], tmp_path)
        asyncio.run(command.execute())
        assert command.result is not None
        assert command.result.status == FixedCommandStatus.DONE
        assert command.result.exit_code == 0
        assert command.result.output.splitlines() == ["hello"]

    def test_exit_three_gives_failed_keeping_stdout_and_stderr(self, tmp_path: Path) -> None:
        code = "import sys; print('out'); print('err', file=sys.stderr); sys.exit(3)"
        command = self._command([sys.executable, "-c", code], tmp_path)
        asyncio.run(command.execute())
        assert command.result is not None
        assert command.result.status == FixedCommandStatus.FAILED
        assert command.result.exit_code == 3
        assert "out" in command.result.output.splitlines()
        assert "err" in command.result.output.splitlines()

    def test_a_large_output_is_captured_whole(self, tmp_path: Path) -> None:
        code = "for i in range(20000): print('x' * 49)"
        command = self._command([sys.executable, "-c", code], tmp_path)
        asyncio.run(command.execute())
        assert command.result is not None
        lines = command.result.output.splitlines()
        assert len(lines) == 20000
        assert all(line == "x" * 49 for line in lines)

    def test_paths_holding_spaces_run(self, tmp_path: Path) -> None:
        folder = tmp_path / "a folder"
        folder.mkdir()
        script = folder / "my script.py"
        script.write_text("import os\nprint(os.path.basename(os.getcwd()))\n", encoding="utf-8")
        command = self._command([sys.executable, str(script)], folder)
        asyncio.run(command.execute())
        assert command.result is not None
        assert command.result.exit_code == 0
        assert command.result.output.splitlines() == ["a folder"]

    def test_an_argument_holding_spaces_arrives_as_one_argument(self, tmp_path: Path) -> None:
        code = "import sys; print(len(sys.argv)); print(sys.argv[1])"
        command = self._command([sys.executable, "-c", code, "one two  three"], tmp_path)
        asyncio.run(command.execute())
        assert command.result is not None
        assert command.result.output.splitlines() == ["2", "one two  three"]

    @pytest.mark.parametrize("argument", ["a && echo b", "$HOME", "`echo b`", "a; echo b"])
    def test_shell_syntax_is_passed_literally(self, tmp_path: Path, argument: str) -> None:
        code = "import sys; print(sys.argv[1])"
        command = self._command([sys.executable, "-c", code, argument], tmp_path)
        asyncio.run(command.execute())
        assert command.result is not None
        assert command.result.output.splitlines() == [argument]

    def test_result_is_none_before_run(self, tmp_path: Path) -> None:
        command = self._command([sys.executable, "-c", "pass"], tmp_path)
        assert command.result is None

    def test_close_before_initialize_raises_nothing(self, tmp_path: Path) -> None:
        command = self._command([sys.executable, "-c", "pass"], tmp_path)
        asyncio.run(command.close())

    def test_an_empty_argv_is_unstartable(self, tmp_path: Path) -> None:
        with pytest.raises(SEFixedCommandUnstartable):
            asyncio.run(self._command([], tmp_path).execute())

    def test_a_missing_executable_is_unstartable(self, tmp_path: Path) -> None:
        with pytest.raises(SEFixedCommandUnstartable):
            asyncio.run(self._command(["no-such-executable-hscaffold"], tmp_path).execute())

    def test_a_missing_working_folder_is_unstartable(self, tmp_path: Path) -> None:
        with pytest.raises(SEFixedCommandUnstartable):
            asyncio.run(self._command([sys.executable, "-c", "pass"], tmp_path / "absent").execute())

    def test_a_process_still_running_is_killed_by_close(self, tmp_path: Path) -> None:
        command = self._command([sys.executable, "-c", "import time; time.sleep(60)"], tmp_path)

        async def start_then_close() -> Optional[int]:
            await command.initialize()
            task = asyncio.create_task(command.run())
            while command.process is None:
                await asyncio.sleep(0.01)
            await command.close()
            await task
            return command.process.returncode

        assert asyncio.run(start_then_close()) is not None
        assert command.result is not None
        assert command.result.status == FixedCommandStatus.FAILED

    def test_it_is_an_async_runnable(self, tmp_path: Path) -> None:
        assert isinstance(self._command([sys.executable], tmp_path), AsyncRunnable)

    def test_the_result_holds_the_argv_given(self, tmp_path: Path) -> None:
        argv = [sys.executable, "-c", "pass"]
        command = self._command(argv, tmp_path)
        asyncio.run(command.execute())
        assert command.result is not None
        assert command.result.argv == argv
