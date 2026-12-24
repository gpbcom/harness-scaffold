from __future__ import annotations

# Standard library imports
from typing import ClassVar, FrozenSet, Tuple

# First-party imports
from hscaffold.extension.adapter.ai.tool import AiToolAdapter
from hscaffold.model.extension.adapter.ai.enums import AdapterCapability, FileKind
from hscaffold.model.extension.adapter.ai.headless.command.command import HeadlessCommand
from hscaffold.model.extension.adapter.ai.run.request.request import AgentRequest
from hscaffold.model.extension.adapter.ai.scope.spec.spec import ScopeSpec


class BareAiToolAdapter(AiToolAdapter):
    """An adapter whose tool has neither skills nor custom commands."""

    ID: ClassVar[str] = "bare-fake"
    DISPLAY_NAME: ClassVar[str] = "Bare Fake"
    EXECUTABLE: ClassVar[str] = "bare-fake"
    CAPABILITIES: ClassVar[FrozenSet[AdapterCapability]] = frozenset({AdapterCapability.INSTRUCTIONS})
    PROJECT_KINDS: ClassVar[Tuple[FileKind, ...]] = (FileKind.INSTRUCTIONS,)

    def _target_path(self, kind: FileKind, name: str, scope: ScopeSpec) -> str:
        return f".bare-fake/{name}"

    def _headless_command(self, executable: str, request: AgentRequest, model: str) -> HeadlessCommand:
        return self._headless([executable], request, request.prompt)
