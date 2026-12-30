from __future__ import annotations

# Standard library imports
from typing import Type

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.agent import exception
from hscaffold.core.agent.exception import (
    SEAgentPackBodyMissing,
    SEAgentPackError,
    SEAgentPackFileInvalid,
    SEAgentPackFileUnreadable,
    SEAgentPackSectionInvalid,
)
from hscaffold.core.exception import SEError


class TestAgentPackErrors:
    def test_the_family_base_subclasses_the_error_root(self) -> None:
        assert issubclass(SEAgentPackError, SEError)

    @pytest.mark.parametrize(
        "error",
        [SEAgentPackBodyMissing, SEAgentPackFileInvalid, SEAgentPackFileUnreadable, SEAgentPackSectionInvalid],
    )
    def test_every_error_is_an_agent_pack_error(self, error: Type[SEAgentPackError]) -> None:
        assert issubclass(error, SEAgentPackError)

    def test_an_agent_pack_error_can_be_caught_as_the_error_root(self) -> None:
        with pytest.raises(SEError):
            raise SEAgentPackBodyMissing("The planner has no body.", "Add the file.")

    def test_the_package_exports_every_error_in_a_sorted_list(self) -> None:
        assert exception.__all__ == [
            "SEAgentPackBodyMissing",
            "SEAgentPackError",
            "SEAgentPackFileInvalid",
            "SEAgentPackFileUnreadable",
            "SEAgentPackSectionInvalid",
        ]
