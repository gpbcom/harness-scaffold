from __future__ import annotations

# Standard library imports
from typing import List, Type

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.module.adoption.exception import SEAdoptionError
from hscaffold.module.adoption.review.exception import SEReviewError, SEReviewFileError

ALL_ERRORS: List[Type[SEReviewError]] = [SEReviewError, SEReviewFileError]


class TestReviewErrors:
    def test_the_base_error_subclasses_the_adoption_error(self) -> None:
        assert issubclass(SEReviewError, SEAdoptionError)

    def test_the_file_error_subclasses_the_review_error(self) -> None:
        assert issubclass(SEReviewFileError, SEReviewError)

    @pytest.mark.parametrize("error_class", ALL_ERRORS)
    def test_each_error_subclasses_the_adoption_error(self, error_class: Type[SEReviewError]) -> None:
        assert issubclass(error_class, SEAdoptionError)

    @pytest.mark.parametrize("error_class", ALL_ERRORS)
    def test_each_error_exits_with_the_failure_code(self, error_class: Type[SEReviewError]) -> None:
        assert error_class.EXIT_CODE == ExitCode.FAILURE
        assert error_class("cause", "action").exit_code == ExitCode.FAILURE

    @pytest.mark.parametrize("error_class", ALL_ERRORS)
    def test_an_error_keeps_its_cause_and_action(self, error_class: Type[SEReviewError]) -> None:
        error = error_class("review.yaml line 3: bad.", "Fix it.")
        assert error.cause == "review.yaml line 3: bad."
        assert error.action == "Fix it."

    @pytest.mark.parametrize("error_class", ALL_ERRORS)
    def test_an_error_can_be_raised_and_caught_as_the_base(self, error_class: Type[SEReviewError]) -> None:
        with pytest.raises(SEReviewError):
            raise error_class("cause", "action")
