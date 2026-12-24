from __future__ import annotations

# Standard library imports
from typing import ClassVar, FrozenSet, Tuple

# First-party imports
from hscaffold.extension.adapter.ai.tool import AiToolAdapter
from hscaffold.model.extension.adapter.ai.enums import AdapterCapability, FileKind
from hscaffold.model.extension.adapter.ai.headless.command.command import HeadlessCommand
from hscaffold.model.extension.adapter.ai.run.request.request import AgentRequest
from hscaffold.model.extension.adapter.ai.scope.spec.spec import ScopeSpec


class CommandAiToolAdapter(AiToolAdapter):
    """An adapter whose tool has custom commands and no skills."""

    ID: ClassVar[str] = "command-fake"
    DISPLAY_NAME: ClassVar[str] = "Command Fake"
    EXECUTABLE: ClassVar[str] = "command-fake"
    CAPABILITIES: ClassVar[FrozenSet[AdapterCapability]] = frozenset(
        {AdapterCapability.INSTRUCTIONS, AdapterCapability.COMMANDS}
    )
    PROJECT_KINDS: ClassVar[Tuple[FileKind, ...]] = (FileKind.INSTRUCTIONS, FileKind.COMMAND)

    def _target_path(self, kind: FileKind, name: str, scope: ScopeSpec) -> str:
        return f".command-fake/{kind.value}/{name}.md"

    def _headless_command(self, executable: str, request: AgentRequest, model: str) -> HeadlessCommand:
        return self._headless([executable], request, request.prompt)
