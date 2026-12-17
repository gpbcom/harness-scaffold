from __future__ import annotations

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.extension.adapter.pm.project.board.board import ProjectBoard
from hscaffold.model.extension.adapter.pm.project.board.exception import (
    SEInvalidProjectBoardException,
    SEProjectBoardInvalidName,
    SEProjectBoardInvalidToolId,
    SEProjectBoardInvalidUrl,
)

VALID = {"tool-id": "github", "name": "Roadmap", "url": "https://example.com/board"}


class TestProjectBoard:
    def test_defaults(self) -> None:
        board = ProjectBoard(tool_id="github", name="Roadmap")
        assert board.url is None
        for missing in ("tool-id", "name"):
            data = {key: value for key, value in VALID.items() if key != missing}
            with pytest.raises(ValidationError):
                ProjectBoard.model_validate(data)

    def test_full_valid_construction(self) -> None:
        board = ProjectBoard(tool_id=" github ", name=" Roadmap ", url=" https://example.com/board ")
        assert board.tool_id == "github"
        assert board.name == "Roadmap"
        assert board.url == "https://example.com/board"

    def test_none_becomes_the_default(self) -> None:
        assert ProjectBoard.model_validate({**VALID, "url": None}).url is None
        for field in ("tool-id", "name"):
            with pytest.raises((SEInvalidProjectBoardException, ValidationError)):
                ProjectBoard.model_validate({**VALID, field: None})

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("tool-id", "", SEProjectBoardInvalidToolId),
            ("tool-id", "   ", SEProjectBoardInvalidToolId),
            ("tool-id", 3, SEProjectBoardInvalidToolId),
            ("name", "", SEProjectBoardInvalidName),
            ("name", "   ", SEProjectBoardInvalidName),
            ("name", 3, SEProjectBoardInvalidName),
            ("url", "", SEProjectBoardInvalidUrl),
            ("url", "   ", SEProjectBoardInvalidUrl),
            ("url", 3, SEProjectBoardInvalidUrl),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: type) -> None:
        with pytest.raises(exception) as raised:
            ProjectBoard.model_validate({**VALID, field: value})
        assert isinstance(raised.value, SEInvalidProjectBoardException)
        assert isinstance(raised.value, SEInvalidModelException)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises((SEInvalidProjectBoardException, ValidationError)):
            ProjectBoard.model_validate({**VALID, "colour": "red"})

    def test_round_trip(self) -> None:
        board = ProjectBoard.model_validate(VALID)
        assert board.model_dump() == VALID
        assert ProjectBoard.model_validate(board.model_dump()) == board
        assert ProjectBoard.model_validate_json(board.model_dump_json()) == board

    def test_the_model_is_frozen(self) -> None:
        board = ProjectBoard.model_validate(VALID)
        with pytest.raises(ValidationError):
            board.name = "x"
