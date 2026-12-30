from __future__ import annotations

from typing import Callable, Dict, List

import pytest
import typer
from typer.core import TyperGroup, TyperOption
from typer.testing import Result

from hscaffold.command.hscaffold import HscaffoldCommand
from hscaffold.command.ticket.ticket import TicketCommand

FLAGS = ["--force", "--no-pilots"]


class TestTicketRunOptions:
    def _options(self) -> Dict[str, TyperOption]:
        application = typer.main.get_command(HscaffoldCommand().application())
        assert isinstance(application, TyperGroup)
        ticket = application.commands["ticket"]
        assert isinstance(ticket, TyperGroup)
        params = ticket.commands["run"].params
        return {name: param for param in params if isinstance(param, TyperOption) for name in param.opts}

    @pytest.mark.parametrize("flag", FLAGS)
    def test_ticket_run_has_the_flag_and_it_is_off_by_default(self, flag: str) -> None:
        options = self._options()

        assert flag in options
        assert options[flag].is_flag
        assert options[flag].default is False

    def test_the_help_of_force_says_what_it_skips_and_what_it_never_does(self) -> None:
        options = self._options()

        assert "--force" in options
        assert options["--force"].help == TicketCommand.FORCE_HELP

    def test_the_help_of_no_pilots_says_that_no_pilot_ticket_goes_first(self) -> None:
        options = self._options()

        assert "--no-pilots" in options
        assert options["--no-pilots"].help == TicketCommand.NO_PILOTS_HELP

    def test_the_help_of_ticket_run_lists_both_flags(self, invoke: Callable[[List[str]], Result]) -> None:
        result = invoke(["ticket", "run", "--help"])

        assert result.exit_code == 0, result.output
        for flag in FLAGS:
            assert flag in result.output
