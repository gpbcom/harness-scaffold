from __future__ import annotations

from hscaffold.module.ticket.exception import SETicketError
from hscaffold.module.ticket.pack import exception as pack_exception
from hscaffold.module.ticket.pack.exception import SETicketPackError, SETicketPackRefused


class TestTicketPackErrors:
    def test_a_refused_pack_is_an_error_of_the_tickets_and_of_the_packs(self) -> None:
        error = SETicketPackRefused("The pack house is missing.", "Add it.")

        assert isinstance(error, SETicketPackError)
        assert isinstance(error, SETicketError)

    def test_a_refused_pack_keeps_its_cause_and_its_action(self) -> None:
        error = SETicketPackRefused("The pack house is missing.", "Add it.")

        assert error.cause == "The pack house is missing."
        assert error.action == "Add it."

    def test_the_package_exports_both_errors_sorted(self) -> None:
        assert pack_exception.__all__ == sorted(pack_exception.__all__)
        assert {"SETicketPackError", "SETicketPackRefused"} <= set(pack_exception.__all__)
