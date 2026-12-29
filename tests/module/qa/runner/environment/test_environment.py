from __future__ import annotations

# Standard library imports
import asyncio
import logging
import sys
from pathlib import Path
from typing import ClassVar, Optional

# Third-party imports
import pytest

# First-party imports
from hscaffold.module.qa.runner.environment.environment import BuildEnvironmentProcess
from hscaffold.module.qa.runner.exception import SEQaRunnerEnvironmentFailed


class TestBuildEnvironmentProcess:
    STAND_IN: ClassVar[Path] = Path(__file__).with_name("stand_in_environment.py")
    COMMIT: ClassVar[str] = "0a1b2c3d4e5f"

    def _process(self, folder: Path, mode: str, start_timeout_s: Optional[float] = 60.0) -> BuildEnvironmentProcess:
        command = [sys.executable, str(self.STAND_IN), mode]
        return BuildEnvironmentProcess(command, self.COMMIT, folder, start_timeout_s)

    def _beats(self, folder: Path) -> int:
        heartbeat = folder / "heartbeat"
        return heartbeat.stat().st_size if heartbeat.exists() else 0

    def test_initialize_reads_the_printed_address_and_build(self, tmp_path: Path) -> None:
        process = self._process(tmp_path, "serve")

        async def scenario() -> None:
            try:
                await process.initialize()
                assert process.environment is not None
                assert process.environment.address == "http://127.0.0.1:8080"
                assert process.environment.build == f"build-{self.COMMIT}"
            finally:
                await process.close()

        asyncio.run(scenario())

    def test_the_commit_reaches_the_command_as_last_argument_and_variable(self, tmp_path: Path) -> None:
        process = self._process(tmp_path, "serve")

        async def scenario() -> None:
            try:
                await process.initialize()
            finally:
                await process.close()

        asyncio.run(scenario())

        assert (tmp_path / "argument").read_text(encoding="utf-8") == self.COMMIT
        assert (tmp_path / "commit").read_text(encoding="utf-8") == self.COMMIT

    def test_noise_lines_are_never_logged_verbatim(self, tmp_path: Path, caplog: pytest.LogCaptureFixture) -> None:
        caplog.set_level(logging.DEBUG)
        process = self._process(tmp_path, "serve")

        async def scenario() -> None:
            try:
                await process.initialize()
            finally:
                await process.close()

        asyncio.run(scenario())

        assert "noise-secret-4471" not in caplog.text

    def test_run_leaves_the_environment_serving(self, tmp_path: Path) -> None:
        process = self._process(tmp_path, "serve")

        async def scenario() -> None:
            try:
                await process.initialize()
                await process.run()
                await self._wait_for_a_beat(tmp_path)
            finally:
                await process.close()

        asyncio.run(scenario())

    def test_the_output_is_drained_after_the_accepted_line(self, tmp_path: Path) -> None:
        process = self._process(tmp_path, "flood")

        async def scenario() -> None:
            try:
                await process.initialize()
                await self._wait_for_a_beat(tmp_path)
                assert (tmp_path / "flooded").exists()
            finally:
                await process.close()

        asyncio.run(scenario())

    def test_close_stops_a_command_still_running_and_is_safe_twice(self, tmp_path: Path) -> None:
        process = self._process(tmp_path, "serve")

        async def scenario() -> None:
            try:
                await process.initialize()
                await self._wait_for_a_beat(tmp_path)
            finally:
                await process.close()
            await self._assert_stopped(tmp_path)
            assert process.exit_code is not None
            exit_code = process.exit_code
            await process.close()
            assert process.exit_code == exit_code

        asyncio.run(scenario())

    def test_close_records_the_exit_code_of_a_command_that_ended_by_itself(self, tmp_path: Path) -> None:
        process = self._process(tmp_path, "once")

        async def scenario() -> None:
            try:
                await process.initialize()
                assert process.environment is not None
                await asyncio.sleep(0.5)
            finally:
                await process.close()

        asyncio.run(scenario())

        assert process.exit_code == 0

    def test_close_is_safe_on_a_process_never_initialised(self, tmp_path: Path) -> None:
        process = self._process(tmp_path, "serve")

        asyncio.run(process.close())

        assert process.environment is None
        assert not (tmp_path / "started").exists()

    def test_execute_leaves_no_command_running(self, tmp_path: Path) -> None:
        process = self._process(tmp_path, "serve")

        async def scenario() -> None:
            await process.execute()
            await self._assert_stopped(tmp_path)

        asyncio.run(scenario())

        assert process.environment is not None

    @pytest.mark.parametrize("mode", ["fail", "noise", "refused"])
    def test_a_command_that_ends_with_no_accepted_line_is_refused(self, tmp_path: Path, mode: str) -> None:
        process = self._process(tmp_path, mode)

        async def scenario() -> None:
            try:
                with pytest.raises(SEQaRunnerEnvironmentFailed):
                    await process.initialize()
            finally:
                await process.close()
            await process.close()

        asyncio.run(scenario())

        assert (tmp_path / "started").exists()
        assert process.environment is None

    def test_a_command_that_cannot_start_is_refused(self, tmp_path: Path) -> None:
        process = BuildEnvironmentProcess([str(tmp_path / "missing-tool")], self.COMMIT, tmp_path)

        async def scenario() -> None:
            try:
                with pytest.raises(SEQaRunnerEnvironmentFailed):
                    await process.initialize()
            finally:
                await process.close()
            await process.close()

        asyncio.run(scenario())

        assert process.environment is None

    def test_a_command_past_its_start_time_limit_is_refused_and_stopped(self, tmp_path: Path) -> None:
        process = self._process(tmp_path, "hang", start_timeout_s=3.0)

        async def scenario() -> None:
            try:
                with pytest.raises(SEQaRunnerEnvironmentFailed):
                    await process.initialize()
                assert self._beats(tmp_path) > 0
                await self._assert_stopped(tmp_path)
            finally:
                await process.close()

        asyncio.run(scenario())

        assert process.environment is None

    def test_two_runs_with_the_same_inputs_give_the_same_environment(self, tmp_path: Path) -> None:
        first = self._process(tmp_path, "serve")
        second = self._process(tmp_path, "serve")

        async def scenario() -> None:
            for process in (first, second):
                try:
                    await process.initialize()
                finally:
                    await process.close()

        asyncio.run(scenario())

        assert first.environment is not None
        assert first.environment == second.environment

    async def _wait_for_a_beat(self, folder: Path) -> None:
        seen = self._beats(folder)
        for _ in range(200):
            if self._beats(folder) > seen:
                return
            await asyncio.sleep(0.05)
        pytest.fail("The command is not running.")

    async def _assert_stopped(self, folder: Path) -> None:
        seen = self._beats(folder)
        await asyncio.sleep(0.5)
        assert self._beats(folder) == seen
