from __future__ import annotations

# Standard library imports
from typing import Dict, List, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.core.skill.command import exception as exceptions
from hscaffold.model.core.skill.command.command import HarnessCommand
from hscaffold.model.core.skill.command.enums import CommandKind
from hscaffold.model.core.skill.command.exception import (
    SEHarnessCommandInvalidArguments,
    SEHarnessCommandInvalidConfirms,
    SEHarnessCommandInvalidKind,
    SEHarnessCommandInvalidName,
    SEHarnessCommandInvalidNeedsScheduler,
    SEHarnessCommandInvalidSideEffects,
    SEHarnessCommandInvalidSummary,
    SEHarnessCommandInvalidWords,
    SEHarnessCommandNoWords,
    SEInvalidHarnessCommandException,
)


def a_command(**changes: JsonValue) -> HarnessCommand:
    data: Dict[str, JsonValue] = {
        "name": "tickets-approve",
        "words": ["ticket", "approve"],
        "kind": "person",
        "summary": "Approve the plans of tickets.",
    }
    data.update(changes)
    return HarnessCommand.model_validate(data)


class TestHarnessCommand:
    def test_defaults(self) -> None:
        command = HarnessCommand.model_validate({"name": "init", "kind": "terminal", "summary": "Set up a project."})
        assert command.words == []
        assert command.arguments == ""
        assert command.confirms is False
        assert command.side_effects is False
        assert command.needs_scheduler is False

    def test_full_valid_construction(self) -> None:
        command = a_command(
            name="  tickets-approve  ",
            arguments="  <refs>  ",
            kind=CommandKind.PERSON,
            confirms=True,
            summary="  Approve the plans of tickets.  ",
            **{"side-effects": True, "needs-scheduler": True},
        )
        assert command.name == "tickets-approve"
        assert command.words == ["ticket", "approve"]
        assert command.arguments == "<refs>"
        assert command.kind is CommandKind.PERSON
        assert command.confirms is True
        assert command.summary == "Approve the plans of tickets."
        assert command.side_effects is True
        assert command.needs_scheduler is True

    def test_none_becomes_the_default(self) -> None:
        command = a_command(
            kind="terminal",
            words=None,
            arguments=None,
            confirms=None,
            **{"side-effects": None, "needs-scheduler": None},
        )
        assert command.words == []
        assert command.arguments == ""
        assert command.confirms is False
        assert command.side_effects is False
        assert command.needs_scheduler is False

    @pytest.mark.parametrize(
        ("field", "bad", "exception"),
        [
            ("name", None, SEHarnessCommandInvalidName),
            ("name", 5, SEHarnessCommandInvalidName),
            ("name", "", SEHarnessCommandInvalidName),
            ("name", "   ", SEHarnessCommandInvalidName),
            ("words", "ticket approve", SEHarnessCommandInvalidWords),
            ("words", ["ticket", 5], SEHarnessCommandInvalidWords),
            ("words", ["ticket", ""], SEHarnessCommandInvalidWords),
            ("words", ["Ticket"], SEHarnessCommandInvalidWords),
            ("words", ["ticket approve"], SEHarnessCommandInvalidWords),
            ("words", ["ticket_approve"], SEHarnessCommandInvalidWords),
            ("words", ["-approve"], SEHarnessCommandInvalidWords),
            ("arguments", 5, SEHarnessCommandInvalidArguments),
            ("arguments", ["<refs>"], SEHarnessCommandInvalidArguments),
            ("kind", None, SEHarnessCommandInvalidKind),
            ("kind", "robot", SEHarnessCommandInvalidKind),
            ("kind", 1, SEHarnessCommandInvalidKind),
            ("confirms", "yes", SEHarnessCommandInvalidConfirms),
            ("confirms", 1, SEHarnessCommandInvalidConfirms),
            ("side-effects", "yes", SEHarnessCommandInvalidSideEffects),
            ("side-effects", 1, SEHarnessCommandInvalidSideEffects),
            ("needs-scheduler", "yes", SEHarnessCommandInvalidNeedsScheduler),
            ("needs-scheduler", 1, SEHarnessCommandInvalidNeedsScheduler),
            ("summary", None, SEHarnessCommandInvalidSummary),
            ("summary", "", SEHarnessCommandInvalidSummary),
            ("summary", "   ", SEHarnessCommandInvalidSummary),
            ("summary", 5, SEHarnessCommandInvalidSummary),
        ],
    )
    def test_rejects_bad_values(self, field: str, bad: JsonValue, exception: Type[SEInvalidModelException]) -> None:
        with pytest.raises(exception):
            a_command(**{field: bad})

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError, match="extra"):
            a_command(colour="red")

    def test_round_trip(self) -> None:
        command = a_command(arguments="<refs>", confirms=True, **{"side-effects": True, "needs-scheduler": True})
        assert command.model_dump()["side-effects"] is True
        assert command.model_dump()["needs-scheduler"] is True
        assert HarnessCommand.model_validate(command.model_dump()) == command
        assert HarnessCommand.model_validate_json(command.model_dump_json()) == command

    @pytest.mark.parametrize(
        "name",
        ["Tickets-approve", "tickets_approve", "tickets approve", "tickets--approve", "-tickets", "tickets-", "1-list"],
    )
    def test_a_name_that_is_not_kebab_case_is_refused(self, name: str) -> None:
        with pytest.raises(SEHarnessCommandInvalidName):
            a_command(name=name)

    @pytest.mark.parametrize("words", [[], None])
    def test_a_person_command_with_no_words_is_refused(self, words: JsonValue) -> None:
        with pytest.raises(SEHarnessCommandNoWords):
            a_command(words=words)

    @pytest.mark.parametrize(
        ("kind", "words", "line"),
        [
            ("person", ["ticket", "approve"], "hscaffold ticket approve"),
            ("terminal", ["init"], "hscaffold init"),
            ("terminal", [], "hscaffold"),
        ],
    )
    def test_the_line_is_the_executable_followed_by_the_words(
        self, kind: str, words: List[JsonValue], line: str
    ) -> None:
        assert a_command(kind=kind, words=words).line() == line

    def test_the_field_name_is_read_as_well_as_the_key(self) -> None:
        assert a_command(side_effects=True).side_effects is True
        assert a_command(needs_scheduler=True).needs_scheduler is True

    def test_the_model_is_frozen(self) -> None:
        command = a_command()
        with pytest.raises(ValidationError):
            command.name = "other"

    def test_every_exception_is_a_harness_command_exception(self) -> None:
        assert issubclass(SEInvalidHarnessCommandException, SEInvalidModelException)
        assert exceptions.__all__ == sorted(exceptions.__all__)
        assert len(exceptions.__all__) == 10
        for name in exceptions.__all__:
            assert issubclass(getattr(exceptions, name), SEInvalidHarnessCommandException)
