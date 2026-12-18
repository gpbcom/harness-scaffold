from __future__ import annotations

# Standard library imports
import asyncio
from pathlib import Path

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.module.ticket.run.factory.factory import TicketRunFactory
from hscaffold.module.ticket.run.run import TicketRun
from tests.core.git.sample_repository import SampleRepository
from tests.module.ticket.run.helpers import TICKET, a_limit, a_task, write_approved_plan
from tests.module.ticket.run.stand_in_worker import StandInWorkerAdapter


class TestTicketRunFactory:
    def _factory(self, tmp_path: Path) -> TicketRunFactory:
        tasks = [a_task("K01", agent="test-writer", files=["tests/test_new.py"])]
        root = SampleRepository().create(tmp_path)
        write_approved_plan(root, tasks)
        adapter = StandInWorkerAdapter(tmp_path / "stand-in", root, tasks)
        return TicketRunFactory(root, TICKET, adapter=adapter, limit=a_limit())

    def test_create_gives_a_ticket_run(self, tmp_path: Path) -> None:
        assert isinstance(self._factory(tmp_path).create(), TicketRun)

    def test_create_gives_a_new_run_each_time(self, tmp_path: Path) -> None:
        factory = self._factory(tmp_path)
        assert factory.create() is not factory.create()

    def test_a_created_run_has_not_ended_and_runs_with_the_arguments_given(self, tmp_path: Path) -> None:
        run = self._factory(tmp_path).create()
        assert run.exit_code == ExitCode.FAILURE
        asyncio.run(run.execute())
        assert run.exit_code == ExitCode.SUCCESS
