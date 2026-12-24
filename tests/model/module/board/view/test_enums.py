from __future__ import annotations

# Standard library imports
from enum import StrEnum
from typing import List, Type

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.module.board.view.enums import BoardDataSource, PullRequestCell


class TestEnums:
    def test_the_data_sources_have_their_values_in_order(self) -> None:
        assert [source.name for source in BoardDataSource] == ["CACHE", "FILES", "LIVE"]
        assert [source.value for source in BoardDataSource] == ["cache", "files", "live"]

    def test_the_pull_request_cells_have_their_values_in_order(self) -> None:
        assert [cell.name for cell in PullRequestCell] == ["FOUND", "NONE", "PLAIN_GIT", "UNKNOWN"]
        assert [cell.value for cell in PullRequestCell] == ["found", "none", "plain-git", "unknown"]

    @pytest.mark.parametrize("enum", [BoardDataSource, PullRequestCell])
    def test_each_enum_is_a_str_enum_with_unique_kebab_case_values(self, enum: Type[StrEnum]) -> None:
        values: List[str] = [member.value for member in enum]
        assert issubclass(enum, StrEnum)
        assert len(enum.__members__) == len(set(values))
        assert all("_" not in value and value == value.lower() for value in values)

    @pytest.mark.parametrize("enum", [BoardDataSource, PullRequestCell])
    def test_an_unknown_value_is_refused(self, enum: Type[StrEnum]) -> None:
        with pytest.raises(ValueError, match="lost"):
            enum("lost")
