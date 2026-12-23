from __future__ import annotations

# Standard library imports
from typing import List, Type

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.exception import SEError
from hscaffold.core.exception.enums import ExitCode
from hscaffold.engine.orchestrator.routing import exception as routing_exceptions
from hscaffold.engine.orchestrator.routing.exception import (
    SERoutingError,
    SERoutingToolMissingError,
    SERoutingToolUnavailableError,
)


class TestRoutingErrors:
    def test_the_family_base_is_an_error(self) -> None:
        assert issubclass(SERoutingError, SEError)

    @pytest.mark.parametrize("error_class", [SERoutingToolMissingError, SERoutingToolUnavailableError])
    def test_each_error_belongs_to_the_family(self, error_class: Type[SERoutingError]) -> None:
        assert issubclass(error_class, SERoutingError)

    @pytest.mark.parametrize("error_class", [SERoutingError, SERoutingToolMissingError])
    def test_the_cause_and_the_action_read_back(self, error_class: Type[SERoutingError]) -> None:
        error = error_class("The cause.", "The action.")

        assert (error.cause, error.action) == ("The cause.", "The action.")
        assert error.exit_code == ExitCode.FAILURE

    def test_an_unavailable_tool_keeps_its_kind_tool_cause_and_action(self) -> None:
        error = SERoutingToolUnavailableError(" reviewer ", " codex ", "The cause.", "The action.")

        assert (error.kind, error.tool) == ("reviewer", "codex")
        assert (error.cause, error.action) == ("The cause.", "The action.")
        assert error.exit_code == ExitCode.FAILURE

    def test_the_package_re_exports_the_family_sorted(self) -> None:
        names: List[str] = ["SERoutingError", "SERoutingToolMissingError", "SERoutingToolUnavailableError"]

        assert routing_exceptions.__all__ == names
