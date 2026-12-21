from __future__ import annotations

from typing import List, Type

import pytest

from hscaffold.core.exception.enums import ExitCode
from hscaffold.module.qa.exception import SEQaError
from hscaffold.module.qa.persona import exception
from hscaffold.module.qa.persona.exception import (
    SEPersonaError,
    SEPersonaModuleOff,
    SEPersonaOutputInvalid,
    SEPersonaSpecsMissing,
    SEPersonaStoreUnreadable,
    SEPersonaStoreUnwritable,
    SEPersonaToolMissing,
)

SUBCLASSES = [
    SEPersonaModuleOff,
    SEPersonaOutputInvalid,
    SEPersonaSpecsMissing,
    SEPersonaStoreUnreadable,
    SEPersonaStoreUnwritable,
    SEPersonaToolMissing,
]


class TestPersonaErrors:
    @pytest.mark.parametrize("error_class", SUBCLASSES)
    def test_each_error_belongs_to_the_persona_family(self, error_class: Type[SEPersonaError]) -> None:
        assert issubclass(error_class, SEPersonaError)

    def test_the_persona_family_is_a_qa_error(self) -> None:
        assert issubclass(SEPersonaError, SEQaError)

    @pytest.mark.parametrize("error_class", [SEPersonaError, *SUBCLASSES])
    def test_each_class_exits_with_the_failure_code(self, error_class: Type[SEPersonaError]) -> None:
        assert error_class.EXIT_CODE == ExitCode.FAILURE

    @pytest.mark.parametrize("error_class", SUBCLASSES)
    def test_an_error_keeps_its_cause_and_its_action(self, error_class: Type[SEPersonaError]) -> None:
        error = error_class("It failed.", "Fix it.")

        assert error.cause == "It failed."
        assert error.action == "Fix it."
        assert error.exit_code == ExitCode.FAILURE

    def test_the_package_exports_every_error_in_a_sorted_list(self) -> None:
        names: List[str] = list(exception.__all__)

        assert names == sorted(names)
        assert names == [
            "SEPersonaError",
            "SEPersonaModuleOff",
            "SEPersonaOutputInvalid",
            "SEPersonaSpecsMissing",
            "SEPersonaStoreUnreadable",
            "SEPersonaStoreUnwritable",
            "SEPersonaToolMissing",
        ]
