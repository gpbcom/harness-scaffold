from __future__ import annotations

# Standard library imports
from pathlib import Path

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.module.ticket.group.run.factory.factory import TicketGroupRunFactory
from hscaffold.module.ticket.group.run.run import TicketGroupRun
from tests.module.ticket.group.run.helpers import a_project
from tests.module.ticket.run.helpers import a_limit


class TestTicketGroupRunFactory:
    def _factory(self, tmp_path: Path) -> TicketGroupRunFactory:
        root, _ = a_project(tmp_path, {"T1.01": ["src/a.py"], "T1.02": ["src/b.py"]})
        return TicketGroupRunFactory(root, ["T1.01", "T1.02"], limit=a_limit())

    def test_a_created_run_neither_forces_nor_skips_the_pilots_by_default(self, tmp_path: Path) -> None:
        run = self._factory(tmp_path).create()
        assert run.force is False
        assert run.pilots is True

    @pytest.mark.parametrize(("force", "pilots"), [(True, True), (False, False), (True, False)])
    def test_the_force_and_pilot_choices_reach_the_created_run(self, tmp_path: Path, force: bool, pilots: bool) -> None:
        root, _ = a_project(tmp_path, {"T1.01": ["src/a.py"]})
        run = TicketGroupRunFactory(root, ["T1.01"], limit=a_limit(), force=force, pilots=pilots).create()
        assert run.force is force
        assert run.pilots is pilots

    def test_create_gives_a_ticket_group_run(self, tmp_path: Path) -> None:
        assert isinstance(self._factory(tmp_path).create(), TicketGroupRun)

    def test_create_gives_a_new_run_each_time(self, tmp_path: Path) -> None:
        factory = self._factory(tmp_path)
        assert factory.create() is not factory.create()

    def test_a_created_run_has_not_started_anything(self, tmp_path: Path) -> None:
        run = self._factory(tmp_path).create()
        assert run.exit_code == ExitCode.FAILURE
        assert run.started == []
