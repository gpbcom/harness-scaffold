from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
import yaml
from pydantic import JsonValue

# First-party imports
from hscaffold.model.core.config.board.watch.exception import (
    SEBoardWatchConfigInvalidMaxComments,
    SEBoardWatchConfigInvalidMaxFiles,
    SEBoardWatchConfigInvalidMaxLines,
    SEBoardWatchConfigInvalidReviewBots,
    SEInvalidBoardWatchConfigException,
)
from hscaffold.model.core.config.board.watch.watch import BoardWatchConfig
from hscaffold.model.core.config.harness.config.exception import (
    SEHarnessConfigUnknownKey,
    SEInvalidHarnessConfigException,
)


class TestBoardWatchConfig:
    def test_defaults(self) -> None:
        config = BoardWatchConfig.model_validate({})

        assert BoardWatchConfig.SECTION == "board.watch"
        assert config.review_bots == []
        assert config.max_comments == 5
        assert config.max_files == 2
        assert config.max_lines == 20

    def test_full_valid_construction(self) -> None:
        config = BoardWatchConfig.model_validate(
            {"review-bots": [" review-bot ", "lint-bot"], "max-comments": 8, "max-files": 3, "max-lines": 40}
        )

        assert config.review_bots == ["review-bot", "lint-bot"]
        assert config.max_comments == 8
        assert config.max_files == 3
        assert config.max_lines == 40

    @pytest.mark.parametrize(
        ("max_comments", "max_files", "max_lines"),
        [(1, 1, 1), (10, 5, 50)],
    )
    def test_the_bounds_themselves_are_accepted(self, max_comments: int, max_files: int, max_lines: int) -> None:
        config = BoardWatchConfig.model_validate(
            {"max-comments": max_comments, "max-files": max_files, "max-lines": max_lines}
        )

        assert (config.max_comments, config.max_files, config.max_lines) == (max_comments, max_files, max_lines)

    def test_the_bounds_are_those_of_the_business_rule(self) -> None:
        assert (BoardWatchConfig.MAX_COMMENTS_MIN, BoardWatchConfig.MAX_COMMENTS_MAX) == (1, 10)
        assert (BoardWatchConfig.MAX_FILES_MIN, BoardWatchConfig.MAX_FILES_MAX) == (1, 5)
        assert (BoardWatchConfig.MAX_LINES_MIN, BoardWatchConfig.MAX_LINES_MAX) == (1, 50)

    def test_none_becomes_the_default(self) -> None:
        config = BoardWatchConfig.model_validate(
            {"review-bots": None, "max-comments": None, "max-files": None, "max-lines": None}
        )

        assert config == BoardWatchConfig.model_validate({})

    @pytest.mark.parametrize(
        ("key", "value", "error"),
        [
            ("max-comments", True, SEBoardWatchConfigInvalidMaxComments),
            ("max-comments", "3", SEBoardWatchConfigInvalidMaxComments),
            ("max-comments", 2.5, SEBoardWatchConfigInvalidMaxComments),
            ("max-comments", 0, SEBoardWatchConfigInvalidMaxComments),
            ("max-comments", 11, SEBoardWatchConfigInvalidMaxComments),
            ("max-files", True, SEBoardWatchConfigInvalidMaxFiles),
            ("max-files", "2", SEBoardWatchConfigInvalidMaxFiles),
            ("max-files", 0, SEBoardWatchConfigInvalidMaxFiles),
            ("max-files", 6, SEBoardWatchConfigInvalidMaxFiles),
            ("max-lines", True, SEBoardWatchConfigInvalidMaxLines),
            ("max-lines", "20", SEBoardWatchConfigInvalidMaxLines),
            ("max-lines", 0, SEBoardWatchConfigInvalidMaxLines),
            ("max-lines", 51, SEBoardWatchConfigInvalidMaxLines),
            ("review-bots", "review-bot", SEBoardWatchConfigInvalidReviewBots),
            ("review-bots", {"login": "review-bot"}, SEBoardWatchConfigInvalidReviewBots),
            ("review-bots", [""], SEBoardWatchConfigInvalidReviewBots),
            ("review-bots", ["   "], SEBoardWatchConfigInvalidReviewBots),
            ("review-bots", [1], SEBoardWatchConfigInvalidReviewBots),
            ("review-bots", ["review-bot", "Review-Bot"], SEBoardWatchConfigInvalidReviewBots),
            ("review-bots", ["review-bot", " review-bot "], SEBoardWatchConfigInvalidReviewBots),
        ],
    )
    def test_rejects_bad_values(
        self, key: str, value: JsonValue, error: Type[SEInvalidBoardWatchConfigException]
    ) -> None:
        with pytest.raises(error):
            BoardWatchConfig.model_validate({key: value})

    @pytest.mark.parametrize(
        "error",
        [
            SEBoardWatchConfigInvalidMaxComments,
            SEBoardWatchConfigInvalidMaxFiles,
            SEBoardWatchConfigInvalidMaxLines,
            SEBoardWatchConfigInvalidReviewBots,
        ],
    )
    def test_every_exception_is_one_of_the_harness_configuration(
        self, error: Type[SEInvalidBoardWatchConfigException]
    ) -> None:
        assert issubclass(error, SEInvalidBoardWatchConfigException)
        assert issubclass(SEInvalidBoardWatchConfigException, SEInvalidHarnessConfigException)

    def test_rejects_unknown_keys(self) -> None:
        data: Dict[str, JsonValue] = {"max-lines": 10, "colour": "red"}

        with pytest.raises(SEHarnessConfigUnknownKey) as caught:
            BoardWatchConfig.model_validate(data)

        assert "board.watch.colour" in caught.value.cause

    def test_round_trip(self) -> None:
        data: Dict[str, JsonValue] = {
            "review-bots": ["review-bot"],
            "max-comments": 7,
            "max-files": 4,
            "max-lines": 30,
        }
        config = BoardWatchConfig.model_validate(data)

        dumped = yaml.safe_load(yaml.safe_dump(config.model_dump(mode="json"), sort_keys=False))

        assert dumped == data
        assert BoardWatchConfig.model_validate(dumped) == config
