from __future__ import annotations

import asyncio
import sys
from pathlib import Path
from typing import List

import pytest

from hscaffold.core.runnable.asynchronous import AsyncRunnable
from hscaffold.engine.orchestrator.notify.sink.command.run.run import CommandSinkRun


class TestCommandSinkRun:
    PROGRAM = Path(__file__).resolve().parents[2] / "stand_in_program.py"

    def _arguments(self, record: Path, *options: str) -> List[str]:
        return [sys.executable, str(self.PROGRAM), str(record), *options]

    def test_it_is_an_asynchronous_runnable(self, tmp_path: Path) -> None:
        run = CommandSinkRun(self._arguments(tmp_path / "runs.jsonl"), 10)
        assert isinstance(run, AsyncRunnable)
        assert run.exit_code is None
        assert run.timed_out is False

    @pytest.mark.parametrize("code", [0, 1, 7])
    def test_the_exit_code_of_the_program_is_kept(self, tmp_path: Path, code: int) -> None:
        run = CommandSinkRun(self._arguments(tmp_path / "runs.jsonl", "--exit", str(code)), 30)
        asyncio.run(run.execute())
        assert run.exit_code == code
        assert run.timed_out is False

    def test_the_output_of_the_program_is_discarded(self, tmp_path: Path, capfd: pytest.CaptureFixture[str]) -> None:
        asyncio.run(CommandSinkRun(self._arguments(tmp_path / "runs.jsonl"), 30).execute())
        captured = capfd.readouterr()
        assert "stand-in-standard-output" not in captured.out
        assert "stand-in-standard-error" not in captured.err

    def test_a_program_past_the_timeout_is_killed(self, tmp_path: Path) -> None:
        record = tmp_path / "runs.jsonl"
        run = CommandSinkRun(self._arguments(record, "--sleep-s", "3"), 1)

        async def scenario() -> None:
            await run.execute()
            await asyncio.sleep(3)

        asyncio.run(scenario())
        assert run.timed_out is True
        assert run.exit_code is None
        assert not record.with_suffix(".done").exists()

    def test_close_kills_a_program_still_running(self, tmp_path: Path) -> None:
        record = tmp_path / "runs.jsonl"
        run = CommandSinkRun(self._arguments(record, "--sleep-s", "3"), 30)

        async def scenario() -> None:
            await self._closed_while_running(run, record)
            await asyncio.sleep(3.5)

        asyncio.run(scenario())
        assert not record.with_suffix(".done").exists()

    def test_close_is_safe_when_nothing_was_started(self, tmp_path: Path) -> None:
        run = CommandSinkRun(self._arguments(tmp_path / "runs.jsonl"), 10)

        async def scenario() -> None:
            await run.close()
            await run.initialize()
            await run.close()

        asyncio.run(scenario())
        assert not (tmp_path / "runs.jsonl").exists()

    def test_a_missing_program_raises_and_leaves_no_exit_code(self, tmp_path: Path) -> None:
        run = CommandSinkRun([str(tmp_path / "no-such-program")], 10)
        with pytest.raises(FileNotFoundError):
            asyncio.run(run.execute())
        assert run.exit_code is None
        assert run.timed_out is False

    async def _closed_while_running(self, run: CommandSinkRun, record: Path) -> None:
        await run.initialize()
        running = asyncio.create_task(run.run())
        for _ in range(500):
            if record.exists():
                break
            await asyncio.sleep(0.02)
        assert record.exists()
        await run.close()
        await asyncio.wait_for(running, 5)
