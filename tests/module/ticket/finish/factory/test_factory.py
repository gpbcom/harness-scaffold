from __future__ import annotations

from pathlib import Path

from hscaffold.core.exception.enums import ExitCode
from hscaffold.module.ticket.finish.factory.factory import TicketFinishFactory
from hscaffold.module.ticket.finish.finish import TicketFinish
from tests.module.ticket.run.helpers import TICKET, a_console


class TestTicketFinishFactory:
    def test_create_gives_a_new_uninitialised_finish_with_what_it_was_given(self, tmp_path: Path) -> None:
        console = a_console()
        factory = TicketFinishFactory(tmp_path, TICKET, console)
        finish = factory.create()
        assert isinstance(finish, TicketFinish)
        assert finish is not factory.create()
        assert finish.root == tmp_path
        assert finish.ticket_id == TICKET
        assert finish.console is console
        assert finish.host is None
        assert finish.exit_code == ExitCode.FAILURE
        assert finish.branch == ""
