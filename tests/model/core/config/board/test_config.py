from __future__ import annotations

# Standard library imports
from typing import Dict

# Third-party imports
import pytest
import yaml
from pydantic import JsonValue

# First-party imports
from hscaffold.model.core.config.board.config import BoardConfig
from hscaffold.model.core.config.board.exception import SEBoardConfigInvalidCloseDone
from hscaffold.model.core.config.harness.config.exception import SEHarnessConfigUnknownKey


class TestBoardConfig:
    def test_defaults(self) -> None:
        config = BoardConfig.model_validate({})

        assert BoardConfig.SECTION == "board"
        assert config.close_done is True

    def test_full_valid_construction(self) -> None:
        config = BoardConfig.model_validate({"close-done": False})

        assert config.close_done is False

    def test_none_becomes_the_default(self) -> None:
        config = BoardConfig.model_validate({"close-done": None})

        assert config.close_done is True

    @pytest.mark.parametrize("value", [0, 1, "yes", ["true"]])
    def test_rejects_bad_values(self, value: JsonValue) -> None:
        with pytest.raises(SEBoardConfigInvalidCloseDone) as caught:
            BoardConfig.model_validate({"close-done": value})

        assert caught.value.cause == f"Invalid board.close-done: {value!r}."
        assert caught.value.action == "Must be true or false."

    def test_rejects_unknown_keys(self) -> None:
        data: Dict[str, JsonValue] = {"close-done": True, "colour": "red"}

        with pytest.raises(SEHarnessConfigUnknownKey) as caught:
            BoardConfig.model_validate(data)

        assert "board.colour" in caught.value.cause

    def test_round_trip(self) -> None:
        config = BoardConfig.model_validate({"close-done": False})

        dumped = yaml.safe_load(yaml.safe_dump(config.model_dump(mode="json"), sort_keys=False))

        assert dumped == {"close-done": False}
        assert BoardConfig.model_validate(dumped) == config
