from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.model.core.config.language.enums import LanguageCommand
from hscaffold.model.extension.pack.toolchain.proposal.exception import (
    SECommandProposalInvalidCommand,
    SECommandProposalInvalidFile,
    SECommandProposalInvalidLine,
    SECommandProposalInvalidName,
    SECommandProposalInvalidWorkingFolder,
)
from hscaffold.model.extension.pack.toolchain.proposal.proposal import CommandProposal


class TestCommandProposal:
    def valid(self) -> Dict[str, JsonValue]:
        return {"name": "lint", "command": "fake-tool check", "file": "Makefile", "line": 3}

    def test_defaults(self) -> None:
        proposal = CommandProposal.model_validate(self.valid())

        assert proposal.name == LanguageCommand.LINT
        assert proposal.command == "fake-tool check"
        assert proposal.working_folder == "."
        assert proposal.file == "Makefile"
        assert proposal.line == 3
        assert CommandProposal.LINE_MIN == 1

    def test_full_valid_construction(self) -> None:
        proposal = CommandProposal.model_validate(
            {
                "name": "test",
                "command": "  fake-tool run  ",
                "working_folder": " sub/app ",
                "file": " sub/app/Makefile ",
                "line": 12,
            }
        )

        assert proposal.name == LanguageCommand.TEST
        assert proposal.command == "fake-tool run"
        assert proposal.working_folder == "sub/app"
        assert proposal.file == "sub/app/Makefile"
        assert proposal.line == 12

    def test_none_becomes_the_default(self) -> None:
        data = self.valid()
        data["working_folder"] = None

        assert CommandProposal.model_validate(data).working_folder == "."

    def test_a_command_member_is_accepted(self) -> None:
        proposal = CommandProposal(name=LanguageCommand.INSTALL, command="fake-tool i", file="Makefile", line=1)

        assert proposal.name == LanguageCommand.INSTALL

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("name", "deploy", SECommandProposalInvalidName),
            ("name", "", SECommandProposalInvalidName),
            ("name", 5, SECommandProposalInvalidName),
            ("name", True, SECommandProposalInvalidName),
            ("name", None, SECommandProposalInvalidName),
            ("command", "", SECommandProposalInvalidCommand),
            ("command", "   ", SECommandProposalInvalidCommand),
            ("command", 5, SECommandProposalInvalidCommand),
            ("command", True, SECommandProposalInvalidCommand),
            ("command", None, SECommandProposalInvalidCommand),
            ("working_folder", "", SECommandProposalInvalidWorkingFolder),
            ("working_folder", "/absolute", SECommandProposalInvalidWorkingFolder),
            ("working_folder", "../outside", SECommandProposalInvalidWorkingFolder),
            ("working_folder", 5, SECommandProposalInvalidWorkingFolder),
            ("working_folder", True, SECommandProposalInvalidWorkingFolder),
            ("file", "", SECommandProposalInvalidFile),
            ("file", ".", SECommandProposalInvalidFile),
            ("file", "/absolute/Makefile", SECommandProposalInvalidFile),
            ("file", "../Makefile", SECommandProposalInvalidFile),
            ("file", 5, SECommandProposalInvalidFile),
            ("file", True, SECommandProposalInvalidFile),
            ("file", None, SECommandProposalInvalidFile),
            ("line", 0, SECommandProposalInvalidLine),
            ("line", -1, SECommandProposalInvalidLine),
            ("line", True, SECommandProposalInvalidLine),
            ("line", "3", SECommandProposalInvalidLine),
            ("line", 1.5, SECommandProposalInvalidLine),
            ("line", None, SECommandProposalInvalidLine),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: Type[Exception]) -> None:
        data = self.valid()
        data[field] = value

        with pytest.raises(exception):
            CommandProposal.model_validate(data)

    def test_a_refused_command_never_quotes_its_value(self) -> None:
        data = self.valid()
        data["command"] = 12345678

        with pytest.raises(SECommandProposalInvalidCommand) as caught:
            CommandProposal.model_validate(data)

        assert "12345678" not in str(caught.value)

    def test_rejects_unknown_keys(self) -> None:
        data = self.valid()
        data["colour"] = "red"

        with pytest.raises(ValidationError):
            CommandProposal.model_validate(data)

    def test_the_model_is_frozen(self) -> None:
        proposal = CommandProposal.model_validate(self.valid())

        with pytest.raises(ValidationError):
            proposal.line = 2

    def test_round_trip(self) -> None:
        proposal = CommandProposal.model_validate(self.valid())

        assert CommandProposal.model_validate(proposal.model_dump()) == proposal
        assert CommandProposal.model_validate_json(proposal.model_dump_json()) == proposal
