from __future__ import annotations

# Standard library imports
from typing import List, Type

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.exception import SEError
from hscaffold.engine.orchestrator.run.agent import exception as agent_exceptions
from hscaffold.engine.orchestrator.run.agent.exception import SEAgentKindCatalogUnreadable, SEAgentKindError

ALL_ERRORS: List[Type[SEAgentKindError]] = [SEAgentKindError, SEAgentKindCatalogUnreadable]


class TestAgentKindErrors:
    def test_the_family_base_is_an_error(self) -> None:
        assert issubclass(SEAgentKindError, SEError)

    def test_an_unreadable_catalogue_belongs_to_the_family(self) -> None:
        assert issubclass(SEAgentKindCatalogUnreadable, SEAgentKindError)

    @pytest.mark.parametrize("error_class", ALL_ERRORS)
    def test_the_cause_and_the_action_are_kept(self, error_class: Type[SEAgentKindError]) -> None:
        error = error_class("The section cannot be read.", "Fix it.")
        assert (error.cause, error.action) == ("The section cannot be read.", "Fix it.")
        assert str(error) == "The section cannot be read.\nFix it."

    def test_the_package_exports_the_family_in_a_sorted_list(self) -> None:
        assert agent_exceptions.__all__ == sorted(agent_exceptions.__all__)
        assert {error_class.__name__ for error_class in ALL_ERRORS} <= set(agent_exceptions.__all__)
