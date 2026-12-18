from __future__ import annotations

from typing import List, Tuple, Type

import pytest

from hscaffold.core.exception import SEError
from hscaffold.core.exception.enums import ExitCode
from hscaffold.module.setup.interview.facilitation import exception as facilitation_exceptions
from hscaffold.module.setup.interview.facilitation.exception import (
    SEFacilitationAgentFailed,
    SEFacilitationError,
    SEFacilitationTopicUnknown,
)

NAMES: List[str] = ["SEFacilitationAgentFailed", "SEFacilitationError", "SEFacilitationTopicUnknown"]
EXIT_CODES: List[Tuple[Type[SEFacilitationError], ExitCode]] = [
    (SEFacilitationAgentFailed, ExitCode.FAILURE),
    (SEFacilitationError, ExitCode.FAILURE),
    (SEFacilitationTopicUnknown, ExitCode.USAGE),
]


class TestFacilitationErrors:
    @pytest.mark.parametrize("name", NAMES)
    def test_each_error_is_importable_from_the_package(self, name: str) -> None:
        assert hasattr(facilitation_exceptions, name)

    def test_the_package_exports_its_names_sorted(self) -> None:
        assert facilitation_exceptions.__all__ == NAMES
        assert facilitation_exceptions.__all__ == sorted(facilitation_exceptions.__all__)

    def test_the_base_error_subclasses_the_engine_error(self) -> None:
        assert issubclass(SEFacilitationError, SEError)

    @pytest.mark.parametrize(("error_class", "exit_code"), EXIT_CODES)
    def test_each_error_derives_from_the_family_base_and_has_its_exit_code(
        self, error_class: Type[SEFacilitationError], exit_code: ExitCode
    ) -> None:
        assert issubclass(error_class, SEFacilitationError)
        assert exit_code == error_class.EXIT_CODE
        assert error_class("cause.", "action.").exit_code == exit_code

    @pytest.mark.parametrize(("error_class", "exit_code"), EXIT_CODES)
    def test_each_error_keeps_its_cause_and_its_action(
        self, error_class: Type[SEFacilitationError], exit_code: ExitCode
    ) -> None:
        error = error_class("The cause.", "The action.")
        assert error.cause == "The cause."
        assert error.action == "The action."
