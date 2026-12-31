from __future__ import annotations

import asyncio
import json
import sys
from pathlib import Path

from hscaffold.core.runnable.factory.factory import RunnableFactory
from hscaffold.engine.orchestrator.notify.sink.command.run.factory.factory import CommandSinkRunFactory
from hscaffold.engine.orchestrator.notify.sink.command.run.run import CommandSinkRun


class TestCommandSinkRunFactory:
    PROGRAM = Path(__file__).resolve().parents[3] / "stand_in_program.py"

    def _factory(self, record: Path) -> CommandSinkRunFactory:
        return CommandSinkRunFactory([sys.executable, str(self.PROGRAM), str(record), "hello", "--exit", "4"], 30)

    def test_it_is_a_runnable_factory(self, tmp_path: Path) -> None:
        assert isinstance(self._factory(tmp_path / "runs.jsonl"), RunnableFactory)

    def test_each_call_gives_a_new_run(self, tmp_path: Path) -> None:
        factory = self._factory(tmp_path / "runs.jsonl")
        first = factory.create()
        second = factory.create()
        assert isinstance(first, CommandSinkRun)
        assert isinstance(second, CommandSinkRun)
        assert first is not second

    def test_the_run_built_holds_the_arguments_of_the_factory(self, tmp_path: Path) -> None:
        record = tmp_path / "runs.jsonl"
        run = self._factory(record).create()
        asyncio.run(run.execute())
        assert run.exit_code == 4
        assert json.loads(record.read_text(encoding="utf-8")) == ["hello"]
