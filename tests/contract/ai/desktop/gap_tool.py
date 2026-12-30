from __future__ import annotations

# Standard library imports
from typing import ClassVar, FrozenSet, List, Tuple

# First-party imports
from hscaffold.extension.adapter.ai.output import AgentOutputReader
from hscaffold.extension.adapter.ai.tool import AiToolAdapter
from hscaffold.model.core.config.ai.tool.enums import AiToolScope
from hscaffold.model.extension.adapter.ai.desktop.desktop import DesktopProfile
from hscaffold.model.extension.adapter.ai.enums import AdapterCapability, FileKind
from hscaffold.model.extension.adapter.ai.headless.command.command import HeadlessCommand
from hscaffold.model.extension.adapter.ai.run.request.request import AgentRequest
from hscaffold.model.extension.adapter.ai.scope.spec.spec import ScopeSpec


class GapAiTool(AiToolAdapter[AgentOutputReader]):
    """A broken adapter that neither has nor reports any desktop capability: the contract must refuse it.

    Attributes:
        ID (str): ``gap-tool``.
        DISPLAY_NAME (str): ``Gap Tool``.
        EXECUTABLE (str): ``gap-ai-tool``.
        CAPABILITIES (FrozenSet[AdapterCapability]): Every capability but the five desktop ones.
        PROJECT_KINDS (Tuple[FileKind, ...]): ``instructions`` and ``skill``.
    """

    ID: ClassVar[str] = "gap-tool"
    DISPLAY_NAME: ClassVar[str] = "Gap Tool"
    EXECUTABLE: ClassVar[str] = "gap-ai-tool"
    CAPABILITIES: ClassVar[FrozenSet[AdapterCapability]] = frozenset(
        capability
        for capability in AdapterCapability
        if capability.value not in ("plugin-bundle", "mcp-client", "notify", "scheduled-run", "conversation")
    )
    PROJECT_KINDS: ClassVar[Tuple[FileKind, ...]] = (FileKind.INSTRUCTIONS, FileKind.SKILL)

    def _target_path(self, kind: FileKind, name: str, scope: ScopeSpec) -> str:
        return f".gap/{kind.value}/{name}"

    def _headless_command(self, executable: str, request: AgentRequest, model: str) -> HeadlessCommand:
        return HeadlessCommand(arguments=[executable, "--model", model], working_folder=request.worktree)

    def scopes(self) -> List[ScopeSpec]:
        return [ScopeSpec(name=AiToolScope.PROJECT, root=".", kinds=list(self.PROJECT_KINDS))]

    def desktop_profile(self) -> DesktopProfile:
        return DesktopProfile()
