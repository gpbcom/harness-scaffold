from __future__ import annotations

# Standard library imports
from typing import Type

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.rule.hook.owner import exception as package
from hscaffold.model.module.rule.hook.owner.exception import (
    SEFailureOwnersInvalidOpenTickets,
    SEFailureOwnersInvalidOtherFiles,
    SEFailureOwnersInvalidOwn,
    SEInvalidFailureOwnersException,
)
from hscaffold.model.module.rule.hook.owner.exception import failure_owners_exceptions as grouped


class TestFailureOwnersExceptions:
    def test_the_base_is_an_invalid_model_exception(self) -> None:
        assert issubclass(SEInvalidFailureOwnersException, SEInvalidModelException)

    @pytest.mark.parametrize(
        "exception",
        [
            SEFailureOwnersInvalidOpenTickets,
            SEFailureOwnersInvalidOtherFiles,
            SEFailureOwnersInvalidOwn,
        ],
    )
    def test_every_field_exception_subclasses_the_base(self, exception: Type[Exception]) -> None:
        assert issubclass(exception, SEInvalidFailureOwnersException)

    @pytest.mark.parametrize(
        "name",
        [
            "SEInvalidFailureOwnersException",
            "SEFailureOwnersInvalidOpenTickets",
            "SEFailureOwnersInvalidOtherFiles",
            "SEFailureOwnersInvalidOwn",
        ],
    )
    def test_every_exception_is_re_exported(self, name: str) -> None:
        assert name in package.__all__
        assert getattr(package, name) is getattr(grouped, name)

    def test_the_exports_are_sorted(self) -> None:
        assert list(package.__all__) == sorted(package.__all__)
