from __future__ import annotations

# Standard library imports
from typing import ClassVar, List

# First-party imports
from hscaffold.models.ai_adapters.scope_specs.scope_spec import ScopeSpec
from hscaffold.models.config.ai_tools.enums import AiToolScope
from tests.contracts.ai_adapters.fakes.fake_ai_tool_adapter import FakeAiToolAdapter


class ProjectOnlyAiToolAdapter(FakeAiToolAdapter):
    """An adapter whose tool has only the project scope.

    Attributes:
        ID (str): ``project-only-fake``.
    """

    ID: ClassVar[str] = "project-only-fake"

    def scopes(self) -> List[ScopeSpec]:
        return [spec for spec in super().scopes() if spec.name == AiToolScope.PROJECT]
