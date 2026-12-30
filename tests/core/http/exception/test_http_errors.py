from __future__ import annotations

from typing import Type

import pytest

from hscaffold.core.exception import SEError
from hscaffold.core.http import exception as http_exceptions
from hscaffold.core.http.exception import SEHttpError, SEHttpUnreachable


class TestHttpErrors:
    def test_the_package_exports_the_family_sorted(self) -> None:
        assert http_exceptions.__all__ == ["SEHttpError", "SEHttpUnreachable"]

    def test_the_base_is_an_engine_error(self) -> None:
        assert issubclass(SEHttpError, SEError)

    def test_unreachable_is_an_http_error(self) -> None:
        assert issubclass(SEHttpUnreachable, SEHttpError)

    @pytest.mark.parametrize("error_type", [SEHttpError, SEHttpUnreachable])
    def test_each_error_keeps_its_cause_and_action(self, error_type: Type[SEHttpError]) -> None:
        error = error_type("The cause.", "The action.")
        assert (error.cause, error.action) == ("The cause.", "The action.")
        assert str(error) == "The cause.\nThe action."
