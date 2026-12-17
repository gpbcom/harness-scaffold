from __future__ import annotations

# Standard library imports
from typing import ClassVar, List

# First-party imports
from hscaffold.model.core.config.ai.tool.enums import AiToolScope
from hscaffold.model.extension.adapter.ai.scope.spec.spec import ScopeSpec
from tests.contract.ai.fake.tool import FakeAiToolAdapter


class ProjectOnlyAiToolAdapter(FakeAiToolAdapter):
    """An adapter whose tool has only the project scope.

    Attributes:
        ID (str): ``project-only-fake``.
    """

    ID: ClassVar[str] = "project-only-fake"

    def scopes(self) -> List[ScopeSpec]:
        return [spec for spec in super().scopes() if spec.name == AiToolScope.PROJECT]
