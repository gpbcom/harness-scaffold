from __future__ import annotations

# Standard library imports
from typing import List, Type

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.exception import SEError
from hscaffold.core.exception.enums import ExitCode
from hscaffold.engine.managed.generation.scan.mcp import exception as mcp_exceptions
from hscaffold.engine.managed.generation.scan.mcp.exception import (
    SEMcpAnswerFileUnreadable,
    SEMcpAnswerFileUnwritable,
    SEMcpServerCredentialRefused,
    SEMcpServerError,
    SEMcpServerFileUnparsable,
)

ALL_ERRORS: List[Type[SEMcpServerError]] = [
    SEMcpServerError,
    SEMcpAnswerFileUnreadable,
    SEMcpAnswerFileUnwritable,
    SEMcpServerCredentialRefused,
    SEMcpServerFileUnparsable,
]


class TestMcpServerErrors:
    def test_the_package_exports_every_error_sorted(self) -> None:
        assert list(mcp_exceptions.__all__) == sorted(error.__name__ for error in ALL_ERRORS)

    def test_the_base_is_a_harness_error(self) -> None:
        assert issubclass(SEMcpServerError, SEError)

    @pytest.mark.parametrize("error_type", ALL_ERRORS)
    def test_each_error_is_of_the_family_and_exits_with_failure(self, error_type: Type[SEMcpServerError]) -> None:
        assert issubclass(error_type, SEMcpServerError)
        assert error_type.EXIT_CODE == ExitCode.FAILURE

    @pytest.mark.parametrize("error_type", ALL_ERRORS)
    def test_the_message_is_the_cause_then_the_action(self, error_type: Type[SEMcpServerError]) -> None:
        with pytest.raises(SEMcpServerError) as raised:
            raise error_type("The cause.", "The action.")

        assert raised.value.cause == "The cause."
        assert raised.value.action == "The action."
        assert raised.value.message == "The cause.\nThe action."
