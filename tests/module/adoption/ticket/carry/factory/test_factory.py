from __future__ import annotations

from pathlib import Path

import pytest

from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.model.module.adoption.step.option.option import AdoptOptions
from hscaffold.model.module.adoption.ticket.enums import CardCheck
from hscaffold.module.adoption.ticket.carry.carry import TicketCarry
from hscaffold.module.adoption.ticket.carry.factory.factory import TicketCarryFactory
from tests.module.adoption.ticket.carry.carry.helpers import (
    HARNESS_YAML,
    OPEN_TICKETS,
    a_repository,
    put_file,
    run,
    said,
    snapshot,
)
from tests.module.adoption.ticket.carry.stand_in_board import StandInBoard
from tests.module.lifecycle.tty import TtyProbe


class TestTicketCarryFactory:
    @pytest.fixture
    def root(self, tmp_path: Path) -> Path:
        return a_repository(tmp_path)

    def test_each_call_creates_a_new_carry(self, root: Path) -> None:
        factory = TicketCarryFactory(root, AdoptOptions(dry_run=True))

        first = factory.create()

        assert isinstance(first, TicketCarry)
        assert factory.create() is not first

    def test_the_carry_works_on_the_arguments_of_the_factory(self, root: Path) -> None:
        before = snapshot(root)
        probe = TtyProbe(interactive=False)
        board = StandInBoard([])
        carry = TicketCarryFactory(
            root, AdoptOptions(dry_run=True), console=TerminalConsole(probe=probe), board=board
        ).create()

        run(carry)

        assert carry.preview is not None
        assert [ticket.ticket for ticket in carry.preview.tickets] == OPEN_TICKETS
        assert carry.preview.cards_checked
        assert board.refused == []
        assert OPEN_TICKETS[0] in said(probe)
        assert snapshot(root) == before

    def test_with_no_harness_yaml_the_cards_and_pull_requests_are_not_checked(self, root: Path) -> None:
        probe = TtyProbe(interactive=False)
        carry = TicketCarryFactory(root, AdoptOptions(dry_run=True), console=TerminalConsole(probe=probe)).create()

        run(carry)

        assert carry.preview is not None
        assert not carry.preview.cards_checked
        assert not carry.preview.pull_requests_checked

    def test_the_board_is_looked_up_from_harness_yaml(self, root: Path) -> None:
        put_file(root / "harness.yaml", HARNESS_YAML)
        probe = TtyProbe(interactive=False)
        carry = TicketCarryFactory(root, AdoptOptions(dry_run=True), console=TerminalConsole(probe=probe)).create()

        run(carry)

        assert carry.preview is not None
        assert carry.preview.cards_checked
        assert {ticket.card for ticket in carry.preview.tickets} == {CardCheck.MISSING}
