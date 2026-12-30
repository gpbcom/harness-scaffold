from __future__ import annotations

# Standard library imports
from typing import Type

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.exception import SEError
from hscaffold.core.skill import exception
from hscaffold.core.skill.exception import (
    SESkillCatalogInvalid,
    SESkillError,
    SESkillPackInvalid,
    SESkillPackUnreadable,
)


class TestSkillErrors:
    def test_the_family_base_subclasses_the_error_root(self) -> None:
        assert issubclass(SESkillError, SEError)

    def test_an_invalid_catalogue_is_a_skill_error(self) -> None:
        assert issubclass(SESkillCatalogInvalid, SESkillError)

    def test_an_invalid_catalogue_can_be_caught_as_the_error_root(self) -> None:
        with pytest.raises(SEError):
            raise SESkillCatalogInvalid("The catalogue is invalid.", "Fix the section.")

    @pytest.mark.parametrize("error", [SESkillPackInvalid, SESkillPackUnreadable])
    def test_every_skill_pack_error_is_a_skill_error(self, error: Type[SESkillError]) -> None:
        assert issubclass(error, SESkillError)

    def test_the_package_exports_every_error_in_a_sorted_list(self) -> None:
        assert exception.__all__ == [
            "SESkillCatalogInvalid",
            "SESkillError",
            "SESkillPackInvalid",
            "SESkillPackUnreadable",
        ]
