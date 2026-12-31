from __future__ import annotations

from typing import Type

import pytest

import hscaffold.module.board.babysit.exception as exception_package
from hscaffold.core.exception.enums import ExitCode
from hscaffold.module.board.babysit.exception import (
    SEBabysitAnswerFailed,
    SEBabysitBranchMoved,
    SEBabysitError,
    SEBabysitPullRequestClosed,
    SEBabysitPushFailed,
)
from hscaffold.module.board.watch.exception import SEWatchError

MEMBERS = [
    SEBabysitAnswerFailed,
    SEBabysitBranchMoved,
    SEBabysitPullRequestClosed,
    SEBabysitPushFailed,
]
FAMILY = [SEBabysitError, *MEMBERS]


class TestBabysitErrors:
    def test_the_base_error_is_a_watch_error(self) -> None:
        assert issubclass(SEBabysitError, SEWatchError)

    @pytest.mark.parametrize("error_class", MEMBERS)
    def test_every_babysit_error_is_a_babysit_error(self, error_class: Type[SEBabysitError]) -> None:
        assert issubclass(error_class, SEBabysitError)

    @pytest.mark.parametrize("error_class", FAMILY)
    def test_every_babysit_error_fails_with_the_failure_exit_code(self, error_class: Type[SEBabysitError]) -> None:
        assert error_class.EXIT_CODE == ExitCode.FAILURE

    @pytest.mark.parametrize("error_class", FAMILY)
    def test_every_babysit_error_is_importable_from_the_package(self, error_class: Type[SEBabysitError]) -> None:
        assert getattr(exception_package, error_class.__name__) is error_class

    @pytest.mark.parametrize("error_class", FAMILY)
    def test_an_error_keeps_its_cause_and_its_action(self, error_class: Type[SEBabysitError]) -> None:
        error = error_class("The cause.", "The action.")

        assert error.cause == "The cause."
        assert error.action == "The action."

    def test_the_package_exports_every_error_sorted(self) -> None:
        expected = sorted(error_class.__name__ for error_class in FAMILY)

        assert exception_package.__all__ == expected
