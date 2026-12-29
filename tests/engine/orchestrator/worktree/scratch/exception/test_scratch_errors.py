from __future__ import annotations

# Standard library imports
from typing import List, Type

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.exception import SEError
from hscaffold.core.exception.enums import ExitCode
from hscaffold.engine.orchestrator.worktree.scratch import exception
from hscaffold.engine.orchestrator.worktree.scratch.exception import (
    SEAgentWriteRefused,
    SEScratchError,
    SEScratchFolderOutsideError,
    SEScratchUnavailableError,
)

PLAIN_ERRORS: List[Type[SEScratchError]] = [
    SEScratchError,
    SEScratchFolderOutsideError,
    SEScratchUnavailableError,
]


class TestScratchErrors:
    def test_the_base_error_subclasses_the_engine_error(self) -> None:
        assert issubclass(SEScratchError, SEError)

    @pytest.mark.parametrize(
        "error_class", [SEAgentWriteRefused, SEScratchFolderOutsideError, SEScratchUnavailableError]
    )
    def test_each_error_subclasses_the_scratch_error(self, error_class: Type[SEScratchError]) -> None:
        assert issubclass(error_class, SEScratchError)

    @pytest.mark.parametrize("error_class", [*PLAIN_ERRORS, SEAgentWriteRefused])
    def test_each_error_exits_with_the_failure_code(self, error_class: Type[SEScratchError]) -> None:
        assert error_class.EXIT_CODE == ExitCode.FAILURE

    @pytest.mark.parametrize("error_class", PLAIN_ERRORS)
    def test_an_error_keeps_its_cause_and_action(self, error_class: Type[SEScratchError]) -> None:
        error = error_class("  The area cannot be made.  ", "  Run the call again.\n")
        assert error.cause == "The area cannot be made."
        assert error.action == "Run the call again."
        assert error.exit_code == ExitCode.FAILURE

    def test_a_refused_write_keeps_the_changed_paths_in_a_new_list_in_order(self) -> None:
        paths = ("notes.txt", "src/app.py")
        error = SEAgentWriteRefused(paths, "The agent changed 2 paths.", "Check the agent's tools.")
        assert error.paths == ["notes.txt", "src/app.py"]
        assert isinstance(error.paths, list)

    def test_a_refused_write_copies_the_list_it_is_given(self) -> None:
        paths = ["notes.txt"]
        error = SEAgentWriteRefused(paths, "The agent changed 1 path.", "Check the agent's tools.")
        paths.append("src/app.py")
        assert error.paths == ["notes.txt"]

    def test_a_refused_write_keeps_its_cause_and_action(self) -> None:
        error = SEAgentWriteRefused(["notes.txt"], "  The agent changed 1 path.  ", "  Check the agent's tools.\n")
        assert error.cause == "The agent changed 1 path."
        assert error.action == "Check the agent's tools."
        assert error.exit_code == ExitCode.FAILURE

    def test_the_package_exports_the_four_errors_sorted(self) -> None:
        assert exception.__all__ == [
            "SEAgentWriteRefused",
            "SEScratchError",
            "SEScratchFolderOutsideError",
            "SEScratchUnavailableError",
        ]

    def test_a_refused_write_can_be_raised_and_caught_as_the_scratch_error(self) -> None:
        with pytest.raises(SEScratchError):
            raise SEAgentWriteRefused(["notes.txt"], "cause", "action")
