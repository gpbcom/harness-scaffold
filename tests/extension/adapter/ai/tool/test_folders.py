from __future__ import annotations

# Standard library imports
from typing import Callable, List

# Third-party imports
import pytest

# First-party imports
from hscaffold.extension.adapter.ai.tool import AiToolAdapter
from hscaffold.model.core.config.ai.tool.enums import AiToolScope
from hscaffold.model.extension.adapter.ai.enums import FileKind
from hscaffold.model.extension.adapter.ai.exception import SEAdapterScopeUnsupported
from hscaffold.model.extension.adapter.ai.scope.spec.spec import ScopeSpec
from tests.extension.adapter.ai.stub_ai_tool import StubAiToolAdapter

METHODS = ["tool_folders", "folder_exceptions", "key_managed_paths"]


class TestAiToolAdapterFolders:
    def _both_scopes(self) -> StubAiToolAdapter:
        return StubAiToolAdapter(
            scope_specs=[
                ScopeSpec(name=AiToolScope.PROJECT, root=".", kinds=[FileKind.INSTRUCTIONS]),
                ScopeSpec(name=AiToolScope.GLOBAL, root="home", kinds=[FileKind.INSTRUCTIONS]),
            ]
        )

    def _method(self, adapter: AiToolAdapter, name: str) -> Callable[[AiToolScope], List[str]]:
        method: Callable[[AiToolScope], List[str]] = getattr(adapter, name)
        return method

    @pytest.mark.parametrize("name", METHODS)
    @pytest.mark.parametrize("scope", [AiToolScope.PROJECT, AiToolScope.GLOBAL])
    def test_a_method_returns_an_empty_list_by_default_at_every_declared_scope(
        self, name: str, scope: AiToolScope
    ) -> None:
        assert self._method(self._both_scopes(), name)(scope) == []

    @pytest.mark.parametrize("name", METHODS)
    def test_a_method_returns_a_new_list_on_each_call(self, name: str) -> None:
        method = self._method(self._both_scopes(), name)
        first = method(AiToolScope.PROJECT)
        first.append("changed")
        assert method(AiToolScope.PROJECT) == []

    @pytest.mark.parametrize("name", METHODS)
    def test_a_scope_the_adapter_does_not_declare_is_refused(self, name: str) -> None:
        with pytest.raises(SEAdapterScopeUnsupported):
            self._method(StubAiToolAdapter(), name)(AiToolScope.GLOBAL)
