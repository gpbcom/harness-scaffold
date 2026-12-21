from __future__ import annotations

from typing import Type

import pytest

from hscaffold.core.exception import SEError
from hscaffold.model.extension.adapter.git import exception as git_exceptions
from hscaffold.model.extension.adapter.git.exception import (
    SEPipelineReadError,
    SEPipelineReadUnparsableError,
    SEPipelineReadUnreadableError,
)

SUBCLASSES = [SEPipelineReadUnparsableError, SEPipelineReadUnreadableError]


class TestPipelineReadErrors:
    def test_the_family_base_is_an_error(self) -> None:
        assert issubclass(SEPipelineReadError, SEError)

    @pytest.mark.parametrize("error_class", SUBCLASSES)
    def test_every_error_derives_from_the_family_base(self, error_class: Type[SEPipelineReadError]) -> None:
        assert issubclass(error_class, SEPipelineReadError)

    @pytest.mark.parametrize("error_class", [SEPipelineReadError, *SUBCLASSES])
    def test_every_error_keeps_its_cause_and_action(self, error_class: Type[SEPipelineReadError]) -> None:
        error = error_class(" Cannot read ci.yml. ", " Check the file. ")

        assert error.cause == "Cannot read ci.yml."
        assert error.action == "Check the file."

    @pytest.mark.parametrize(
        "name", ["SEPipelineReadError", "SEPipelineReadUnparsableError", "SEPipelineReadUnreadableError"]
    )
    def test_every_error_is_exported_in_a_sorted_all(self, name: str) -> None:
        assert name in git_exceptions.__all__
        assert list(git_exceptions.__all__) == sorted(git_exceptions.__all__)
