from __future__ import annotations

# Standard library imports
from typing import Type

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.core.call.entry import exception
from hscaffold.model.core.call.entry.exception import (
    SEInvalidRetryPolicyEntryException,
    SERetryPolicyEntryInvalidKey,
    SERetryPolicyEntryInvalidPolicy,
)


class TestRetryPolicyEntryExceptions:
    def test_the_base_is_an_invalid_model_exception(self) -> None:
        assert issubclass(SEInvalidRetryPolicyEntryException, SEInvalidModelException)

    @pytest.mark.parametrize("raised", [SERetryPolicyEntryInvalidKey, SERetryPolicyEntryInvalidPolicy])
    def test_each_exception_subclasses_the_base_of_the_model(
        self, raised: Type[SEInvalidRetryPolicyEntryException]
    ) -> None:
        assert issubclass(raised, SEInvalidRetryPolicyEntryException)

    def test_the_package_exports_every_exception_in_order(self) -> None:
        assert exception.__all__ == [
            "SEInvalidRetryPolicyEntryException",
            "SERetryPolicyEntryInvalidKey",
            "SERetryPolicyEntryInvalidPolicy",
        ]
