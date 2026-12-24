from __future__ import annotations

# Standard library imports
from typing import List, Type

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.module.adoption.exception import SEAdoptionError
from hscaffold.module.adoption.inference.exception import (
    SEInferenceAnswerUnreadableError,
    SEInferenceError,
    SEInferenceFolderChangedError,
    SEInferenceToolRefusedError,
)

PLAIN_ERRORS: List[Type[SEInferenceError]] = [
    SEInferenceError,
    SEInferenceAnswerUnreadableError,
    SEInferenceToolRefusedError,
]


class TestInferenceErrors:
    def test_the_base_error_subclasses_the_adoption_error(self) -> None:
        assert issubclass(SEInferenceError, SEAdoptionError)

    @pytest.mark.parametrize("error_class", [*PLAIN_ERRORS, SEInferenceFolderChangedError])
    def test_each_error_subclasses_the_inference_error(self, error_class: Type[SEInferenceError]) -> None:
        assert issubclass(error_class, SEInferenceError)

    @pytest.mark.parametrize("error_class", [*PLAIN_ERRORS, SEInferenceFolderChangedError])
    def test_each_error_exits_with_the_failure_code(self, error_class: Type[SEInferenceError]) -> None:
        assert error_class.EXIT_CODE == ExitCode.FAILURE

    @pytest.mark.parametrize("error_class", PLAIN_ERRORS)
    def test_an_error_keeps_its_cause_and_action(self, error_class: Type[SEInferenceError]) -> None:
        error = error_class("The answer holds no data.", "Run the inference again.")
        assert error.cause == "The answer holds no data."
        assert error.action == "Run the inference again."
        assert error.exit_code == ExitCode.FAILURE

    def test_a_changed_folder_keeps_the_list_of_changed_paths(self) -> None:
        error = SEInferenceFolderChangedError(
            ("src/app.py", "README.md"), "The project folder changed.", "Restore the files."
        )
        assert error.changed == ["src/app.py", "README.md"]
        assert isinstance(error.changed, list)
        assert error.cause == "The project folder changed."
        assert error.action == "Restore the files."

    def test_an_error_can_be_raised_and_caught_as_the_adoption_error(self) -> None:
        with pytest.raises(SEAdoptionError):
            raise SEInferenceFolderChangedError(["a.py"], "cause", "action")
