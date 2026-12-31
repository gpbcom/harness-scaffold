from __future__ import annotations

# Standard library imports
from typing import Dict

# Third-party imports
import pytest
import yaml
from pydantic import JsonValue

# First-party imports
from hscaffold.model.core.config.board.config import BoardConfig
from hscaffold.model.core.config.board.exception import (
    SEBoardConfigInvalidCloseDone,
    SEBoardConfigInvalidWatch,
    SEInvalidBoardConfigException,
)
from hscaffold.model.core.config.board.watch.exception import SEBoardWatchConfigInvalidMaxLines
from hscaffold.model.core.config.board.watch.watch import BoardWatchConfig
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

        assert dumped["close-done"] is False
        assert dumped.get("watch") is None
        assert BoardConfig.model_validate(dumped) == config

    @pytest.mark.parametrize("data", [{}, {"watch": None}])
    def test_an_absent_watch_section_gives_the_default_settings(self, data: Dict[str, JsonValue]) -> None:
        config = BoardConfig.model_validate(data)

        assert config.watch is None
        assert config.effective_watch == BoardWatchConfig()

    def test_a_watch_mapping_is_validated(self) -> None:
        config = BoardConfig.model_validate({"watch": {"review-bots": ["review-bot"], "max-lines": 30}})

        assert isinstance(config.watch, BoardWatchConfig)
        assert config.watch.review_bots == ["review-bot"]
        assert config.watch.max_lines == 30
        assert config.effective_watch == config.watch
        assert config.close_done is True

    def test_a_bad_watch_setting_is_refused_through_the_board(self) -> None:
        with pytest.raises(SEBoardWatchConfigInvalidMaxLines):
            BoardConfig.model_validate({"watch": {"max-lines": 51}})

    @pytest.mark.parametrize("value", [True, 1, "yes", ["max-lines"]])
    def test_a_watch_that_is_not_a_mapping_is_refused(self, value: JsonValue) -> None:
        with pytest.raises(SEBoardConfigInvalidWatch):
            BoardConfig.model_validate({"watch": value})

        assert issubclass(SEBoardConfigInvalidWatch, SEInvalidBoardConfigException)

    def test_a_watch_section_survives_a_round_trip(self) -> None:
        config = BoardConfig.model_validate({"watch": {"max-comments": 3}})

        dumped = yaml.safe_load(yaml.safe_dump(config.model_dump(mode="json"), sort_keys=False))

        assert dumped["watch"]["max-comments"] == 3
        assert BoardConfig.model_validate(dumped) == config
