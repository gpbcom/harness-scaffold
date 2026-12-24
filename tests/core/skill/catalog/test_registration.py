from __future__ import annotations

# Standard library imports
from typing import List

# Third-party imports
import pytest
import typer
from typer.core import TyperGroup

# First-party imports
from hscaffold.command.hscaffold import HscaffoldCommand
from hscaffold.core.skill.catalog.catalog import HarnessCommandCatalogFile


class TestRegistration:
    def _is_registered(self, words: List[str]) -> bool:
        node = typer.main.get_command(HscaffoldCommand().application())
        for word in words:
            if not isinstance(node, TyperGroup):
                return False
            child = node.get_command(typer.Context(node), word)
            if child is None:
                return False
            node = child
        return bool(words)

    def test_every_person_command_names_a_registered_command(self) -> None:
        commands = HarnessCommandCatalogFile().read().person_commands()

        unregistered = [command.name for command in commands if not self._is_registered(command.words)]

        assert commands
        assert unregistered == []

    @pytest.mark.parametrize(
        "words",
        [[], ["absent"], ["ticket", "absent"], ["ticket", "open", "absent"]],
        ids=["no-word", "unknown-command", "unknown-action", "below-a-command"],
    )
    def test_words_that_name_no_command_are_not_registered(self, words: List[str]) -> None:
        assert not self._is_registered(words)
