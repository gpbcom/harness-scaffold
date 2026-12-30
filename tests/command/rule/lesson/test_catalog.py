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
from hscaffold.model.core.skill.command.enums import CommandKind

COMMANDS = [
    ("rule-lesson-add", ["rule", "lesson", "add"]),
    ("rule-lesson-update", ["rule", "lesson", "update"]),
    ("rule-lesson-list", ["rule", "lesson", "list"]),
]


class TestCatalog:
    @pytest.mark.parametrize(("name", "words"), COMMANDS, ids=[name for name, _ in COMMANDS])
    def test_a_lesson_command_is_a_terminal_command_of_the_catalogue(self, name: str, words: List[str]) -> None:
        command = HarnessCommandCatalogFile().read().find(name)

        assert command is not None
        assert command.words == words
        assert command.kind == CommandKind.TERMINAL
        assert command.confirms is False

    @pytest.mark.parametrize(("name", "words"), COMMANDS, ids=[name for name, _ in COMMANDS])
    def test_the_words_of_a_lesson_command_name_a_registered_command(self, name: str, words: List[str]) -> None:
        node = typer.main.get_command(HscaffoldCommand().application())
        for word in words:
            assert isinstance(node, TyperGroup)
            child = node.get_command(typer.Context(node), word)
            assert child is not None, f"{name}: {word} is not registered."
            node = child
