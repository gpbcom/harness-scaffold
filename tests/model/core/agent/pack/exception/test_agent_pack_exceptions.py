from __future__ import annotations

# Standard library imports
from typing import Type

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.core.agent.pack import exception as package
from hscaffold.model.core.agent.pack.exception import (
    SEAgentPackDuplicateKind,
    SEAgentPackInvalidAgents,
    SEAgentPackInvalidName,
    SEInvalidAgentPackException,
)
from hscaffold.model.core.agent.pack.exception import agent_pack_exceptions as grouped


class TestAgentPackExceptions:
    def test_the_base_is_an_invalid_model_exception(self) -> None:
        assert issubclass(SEInvalidAgentPackException, SEInvalidModelException)

    @pytest.mark.parametrize(
        "exception",
        [
            SEAgentPackDuplicateKind,
            SEAgentPackInvalidAgents,
            SEAgentPackInvalidName,
        ],
    )
    def test_every_exception_subclasses_the_base(self, exception: Type[Exception]) -> None:
        assert issubclass(exception, SEInvalidAgentPackException)

    @pytest.mark.parametrize(
        "name",
        [
            "SEInvalidAgentPackException",
            "SEAgentPackDuplicateKind",
            "SEAgentPackInvalidAgents",
            "SEAgentPackInvalidName",
        ],
    )
    def test_every_exception_is_re_exported(self, name: str) -> None:
        assert name in package.__all__
        assert getattr(package, name) is getattr(grouped, name)

    def test_the_exports_are_sorted(self) -> None:
        assert list(package.__all__) == sorted(package.__all__)
