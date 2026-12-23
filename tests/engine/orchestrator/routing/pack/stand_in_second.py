from __future__ import annotations

# Standard library imports
import sys
from typing import ClassVar, FrozenSet, Tuple

# First-party imports
from hscaffold.extension.adapter.ai.tool import AiToolAdapter
from hscaffold.model.extension.adapter.ai.enums import AdapterCapability, FileKind
from hscaffold.model.extension.adapter.ai.headless.command.command import HeadlessCommand
from hscaffold.model.extension.adapter.ai.run.request.request import AgentRequest
from hscaffold.model.extension.adapter.ai.scope.spec.spec import ScopeSpec


class StandInSecondTool(AiToolAdapter):
    """The second stand-in AI tool of a routed pack run, which never starts an agent.

    Attributes:
        ID (ClassVar[str]): ``second-tool``.
        DISPLAY_NAME (ClassVar[str]): ``Second Stand-in Tool``.
        EXECUTABLE (ClassVar[str]): The Python interpreter.
        CAPABILITIES (ClassVar[FrozenSet[AdapterCapability]]): Every capability.
        FORBIDDEN_ACTIONS (ClassVar[Tuple[str, ...]]): No action.
    """

    ID: ClassVar[str] = "second-tool"
    DISPLAY_NAME: ClassVar[str] = "Second Stand-in Tool"
    EXECUTABLE: ClassVar[str] = sys.executable
    CAPABILITIES: ClassVar[FrozenSet[AdapterCapability]] = frozenset(AdapterCapability)
    FORBIDDEN_ACTIONS: ClassVar[Tuple[str, ...]] = ()

    ############################
    # Internal Helpers Methods #
    ############################

    def _target_path(self, kind: FileKind, name: str, scope: ScopeSpec) -> str:
        return f"{name}.md"

    def _headless_command(self, executable: str, request: AgentRequest, model: str) -> HeadlessCommand:
        return self._headless([executable, "-c", "print('{}')"], request, request.prompt)
