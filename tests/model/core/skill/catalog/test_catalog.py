from __future__ import annotations

# Standard library imports
from typing import Dict, List

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.core.skill.catalog import exception as exceptions
from hscaffold.model.core.skill.catalog.catalog import HarnessCommandCatalog
from hscaffold.model.core.skill.catalog.exception import (
    SEHarnessCommandCatalogDuplicateName,
    SEHarnessCommandCatalogInvalidCommands,
    SEInvalidHarnessCommandCatalogException,
)
from hscaffold.model.core.skill.command.command import HarnessCommand
from hscaffold.model.core.skill.command.exception import SEHarnessCommandInvalidName, SEHarnessCommandNoWords

INIT: Dict[str, JsonValue] = {"name": "init", "words": ["init"], "kind": "terminal", "summary": "Set up a project."}
APPROVE: Dict[str, JsonValue] = {
    "name": "tickets-approve",
    "words": ["ticket", "approve"],
    "kind": "person",
    "summary": "Approve the plans of tickets.",
}
ADOPT: Dict[str, JsonValue] = {"name": "adopt", "words": ["adopt"], "kind": "terminal", "summary": "Adopt a project."}
LIST: Dict[str, JsonValue] = {
    "name": "tickets-list",
    "words": ["ticket", "list"],
    "kind": "person",
    "summary": "List the tickets.",
}
MIXED: List[JsonValue] = [INIT, APPROVE, ADOPT, LIST]


def a_catalog(commands: JsonValue) -> HarnessCommandCatalog:
    return HarnessCommandCatalog.model_validate({"commands": commands})


class TestHarnessCommandCatalog:
    def test_defaults(self) -> None:
        catalog = HarnessCommandCatalog()
        assert catalog.commands == []
        assert catalog.person_commands() == []
        assert catalog.terminal_commands() == []

    def test_full_valid_construction(self) -> None:
        catalog = HarnessCommandCatalog.model_validate({"commands": [HarnessCommand.model_validate(INIT), APPROVE]})
        assert [command.name for command in catalog.commands] == ["init", "tickets-approve"]
        assert all(isinstance(command, HarnessCommand) for command in catalog.commands)

    def test_none_becomes_the_default(self) -> None:
        assert a_catalog(None).commands == []

    @pytest.mark.parametrize("bad", ["init", 5, {"name": "init"}, True])
    def test_rejects_bad_values(self, bad: JsonValue) -> None:
        with pytest.raises(SEHarnessCommandCatalogInvalidCommands):
            a_catalog(bad)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError, match="extra"):
            HarnessCommandCatalog.model_validate({"commands": [], "version": "1"})

    def test_round_trip(self) -> None:
        catalog = a_catalog(MIXED)
        assert HarnessCommandCatalog.model_validate(catalog.model_dump()) == catalog
        assert HarnessCommandCatalog.model_validate_json(catalog.model_dump_json()) == catalog

    def test_an_invalid_entry_raises_the_exception_of_the_command(self) -> None:
        with pytest.raises(SEHarnessCommandInvalidName):
            a_catalog([{**INIT, "name": "Not Kebab"}])

    def test_a_person_entry_with_no_words_is_refused(self) -> None:
        with pytest.raises(SEHarnessCommandNoWords):
            a_catalog([{**APPROVE, "words": []}])

    def test_two_commands_with_one_name_are_refused(self) -> None:
        with pytest.raises(SEHarnessCommandCatalogDuplicateName):
            a_catalog([APPROVE, INIT, {**LIST, "name": "tickets-approve"}])

    def test_the_person_commands_keep_the_order_of_the_catalogue(self) -> None:
        catalog = a_catalog(MIXED)
        assert [command.name for command in catalog.person_commands()] == ["tickets-approve", "tickets-list"]

    def test_the_terminal_commands_keep_the_order_of_the_catalogue(self) -> None:
        catalog = a_catalog(MIXED)
        assert [command.name for command in catalog.terminal_commands()] == ["init", "adopt"]

    def test_a_command_is_found_by_its_name(self) -> None:
        catalog = a_catalog(MIXED)
        assert catalog.find("adopt") == HarnessCommand.model_validate(ADOPT)

    def test_an_unknown_name_finds_nothing(self) -> None:
        assert a_catalog(MIXED).find("tickets-prune") is None

    def test_the_model_is_frozen(self) -> None:
        catalog = a_catalog(MIXED)
        with pytest.raises(ValidationError):
            catalog.commands = []

    def test_every_exception_is_a_harness_command_catalog_exception(self) -> None:
        assert issubclass(SEInvalidHarnessCommandCatalogException, SEInvalidModelException)
        assert exceptions.__all__ == sorted(exceptions.__all__)
        assert len(exceptions.__all__) == 3
        for name in exceptions.__all__:
            assert issubclass(getattr(exceptions, name), SEInvalidHarnessCommandCatalogException)
