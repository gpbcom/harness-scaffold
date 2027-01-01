from __future__ import annotations

# Standard library imports
from typing import Type

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.engine.orchestrator.run.agent.kind.table import exception as package
from hscaffold.model.engine.orchestrator.run.agent.kind.table.exception import (
    SEAgentKindTableInvalidEntry,
    SEAgentKindTableMissingEntry,
    SEInvalidAgentKindTableException,
)


class TestAgentKindTableExceptions:
    def test_the_base_is_an_invalid_model_exception(self) -> None:
        assert issubclass(SEInvalidAgentKindTableException, SEInvalidModelException)

    @pytest.mark.parametrize("exception", [SEAgentKindTableInvalidEntry, SEAgentKindTableMissingEntry])
    def test_every_exception_subclasses_the_base(self, exception: Type[Exception]) -> None:
        assert issubclass(exception, SEInvalidAgentKindTableException)

    def test_the_package_exports_the_three_sorted(self) -> None:
        assert list(package.__all__) == [
            "SEAgentKindTableInvalidEntry",
            "SEAgentKindTableMissingEntry",
            "SEInvalidAgentKindTableException",
        ]
