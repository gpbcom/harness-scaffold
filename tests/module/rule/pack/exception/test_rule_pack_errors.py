from __future__ import annotations

from typing import List, Tuple, Type

import pytest

from hscaffold.core.exception.enums import ExitCode
from hscaffold.module.rule.exception import SERuleError
from hscaffold.module.rule.pack import exception as pack_exception
from hscaffold.module.rule.pack.exception import (
    SERulePackAlreadyAddedError,
    SERulePackBacklogUnreadableError,
    SERulePackContentInvalidError,
    SERulePackError,
    SERulePackRuleAmbiguousError,
    SERulePackRuleTakenError,
    SERulePackRuleUnknownError,
    SERulePackUnknownError,
    SERulePackUnprovedError,
)

CASES: List[Tuple[Type[SERulePackError], ExitCode]] = [
    (SERulePackAlreadyAddedError, ExitCode.USAGE),
    (SERulePackBacklogUnreadableError, ExitCode.FAILURE),
    (SERulePackContentInvalidError, ExitCode.FAILURE),
    (SERulePackRuleAmbiguousError, ExitCode.USAGE),
    (SERulePackRuleTakenError, ExitCode.FAILURE),
    (SERulePackRuleUnknownError, ExitCode.USAGE),
    (SERulePackUnknownError, ExitCode.USAGE),
    (SERulePackUnprovedError, ExitCode.FAILURE),
]
ERRORS = [case[0] for case in CASES]


class TestRulePackErrors:
    def test_the_family_base_is_a_rule_error_that_fails(self) -> None:
        assert issubclass(SERulePackError, SERuleError)
        assert SERulePackError.EXIT_CODE == ExitCode.FAILURE

    @pytest.mark.parametrize("error_class", ERRORS)
    def test_each_error_is_a_direct_subclass_of_the_family_base(self, error_class: Type[SERulePackError]) -> None:
        assert error_class.__bases__ == (SERulePackError,)
        assert issubclass(error_class, SERuleError)

    @pytest.mark.parametrize(("error_class", "exit_code"), CASES)
    def test_each_error_has_its_exit_code(self, error_class: Type[SERulePackError], exit_code: ExitCode) -> None:
        assert exit_code == error_class.EXIT_CODE

    @pytest.mark.parametrize("error_class", [SERulePackError, *ERRORS])
    def test_an_error_keeps_its_cause_and_its_action(self, error_class: Type[SERulePackError]) -> None:
        error = error_class("It failed.", "Fix it.")

        assert error.cause == "It failed."
        assert error.action == "Fix it."

    def test_the_package_re_exports_every_error_in_a_sorted_all(self) -> None:
        expected = sorted(["SERulePackError", *(error.__name__ for error in ERRORS)])

        assert list(pack_exception.__all__) == expected
