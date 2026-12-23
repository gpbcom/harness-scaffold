from __future__ import annotations

# Standard library imports
from pathlib import Path

# First-party imports
from hscaffold.module.ticket.run.factory.factory import TicketRunFactory
from tests.module.ticket.run.helpers import TICKET
from tests.module.ticket.run.tool.first import StandInFirstTool
from tests.module.ticket.run.tool.second import StandInSecondTool


class TestTicketRunFactoryRouting:
    def test_a_created_run_has_the_routing_given(self, tmp_path: Path) -> None:
        first = StandInFirstTool(tmp_path / "first", tmp_path, [])
        second = StandInSecondTool(tmp_path / "second", tmp_path, [])
        routing = StandInFirstTool.routing(first, second, {"reviewer": "codex"})

        run = TicketRunFactory(tmp_path, TICKET, routing=routing).create()

        assert run.routing is routing

    def test_a_created_run_has_no_routing_by_default(self, tmp_path: Path) -> None:
        assert TicketRunFactory(tmp_path, TICKET).create().routing is None
