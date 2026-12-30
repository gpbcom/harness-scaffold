from __future__ import annotations

# Standard library imports
from typing import Type

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.core.skill.definition import exception as exceptions
from hscaffold.model.core.skill.definition.exception import (
    SEInvalidSkillDefinitionException,
    SESkillDefinitionInvalidBody,
    SESkillDefinitionInvalidDescription,
    SESkillDefinitionInvalidName,
    SESkillDefinitionInvalidSideEffects,
)

EXCEPTIONS = [
    SESkillDefinitionInvalidBody,
    SESkillDefinitionInvalidDescription,
    SESkillDefinitionInvalidName,
    SESkillDefinitionInvalidSideEffects,
]


class TestSkillDefinitionExceptions:
    def test_the_base_is_a_model_exception(self) -> None:
        assert issubclass(SEInvalidSkillDefinitionException, SEInvalidModelException)

    @pytest.mark.parametrize("exception", EXCEPTIONS)
    def test_every_exception_is_a_skill_definition_exception(self, exception: Type[Exception]) -> None:
        assert issubclass(exception, SEInvalidSkillDefinitionException)

    def test_the_package_exports_every_exception_sorted(self) -> None:
        expected = [SEInvalidSkillDefinitionException, *EXCEPTIONS]
        assert exceptions.__all__ == sorted(item.__name__ for item in expected)
