from __future__ import annotations

# Standard library imports
from typing import Type

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.exception import SEError
from hscaffold.module.lifecycle.company import exception
from hscaffold.module.lifecycle.company.exception import (
    SECompanyError,
    SECompanyNoPreviousError,
    SECompanyNotExtendedError,
)


class TestCompanyErrors:
    def test_the_base_error_is_an_engine_error(self) -> None:
        assert issubclass(SECompanyError, SEError)

    @pytest.mark.parametrize("error", [SECompanyNoPreviousError, SECompanyNotExtendedError])
    def test_every_company_error_is_of_the_family(self, error: Type[SECompanyError]) -> None:
        raised = error("Something is wrong.", "Put it right.")
        assert isinstance(raised, SECompanyError)
        assert (raised.cause, raised.action) == ("Something is wrong.", "Put it right.")

    def test_the_package_exports_the_errors_in_order(self) -> None:
        assert exception.__all__ == ["SECompanyError", "SECompanyNoPreviousError", "SECompanyNotExtendedError"]
