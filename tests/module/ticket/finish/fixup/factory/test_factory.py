from __future__ import annotations

from pathlib import Path

from hscaffold.core.exception.enums import ExitCode
from hscaffold.module.ticket.finish.fixup.factory.factory import TicketFixupFactory
from hscaffold.module.ticket.finish.fixup.fixup import TicketFixup
from tests.module.ticket.run.helpers import TICKET, a_console


class TestTicketFixupFactory:
    def test_create_gives_a_new_uninitialised_fix_up_with_what_it_was_given(self, tmp_path: Path) -> None:
        console = a_console()
        factory = TicketFixupFactory(tmp_path, TICKET, "Fix the test", ["tests/test_new.py"], True, console)
        fixup = factory.create()
        assert isinstance(fixup, TicketFixup)
        assert fixup is not factory.create()
        assert fixup.root == tmp_path
        assert fixup.ticket_id == TICKET
        assert fixup.subject == "Fix the test"
        assert fixup.paths == ["tests/test_new.py"]
        assert fixup.dry_run is True
        assert fixup.console is console
        assert fixup.host is None
        assert fixup.exit_code == ExitCode.FAILURE
        assert fixup.branch == ""

    def test_a_fix_up_is_not_a_dry_run_unless_asked(self, tmp_path: Path) -> None:
        fixup = TicketFixupFactory(tmp_path, TICKET, "Fix the test", ["tests/test_new.py"]).create()
        assert fixup.dry_run is False
