from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import ClassVar, Dict, FrozenSet, List, Tuple

# First-party imports
from hscaffold.extension.adapter.ai.tool import AiToolAdapter
from hscaffold.model.core.config.ai.tool.enums import AiToolScope
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.extension.adapter.ai.enums import AdapterCapability, FileKind
from hscaffold.model.extension.adapter.ai.file.spec.spec import FileSpec
from hscaffold.model.extension.adapter.ai.headless.command.command import HeadlessCommand
from hscaffold.model.extension.adapter.ai.lack.lack import Lack
from hscaffold.model.extension.adapter.ai.run.enums import AgentTier
from hscaffold.model.extension.adapter.ai.run.output.output import AgentOutput
from hscaffold.model.extension.adapter.ai.run.request.request import AgentRequest
from hscaffold.model.extension.adapter.ai.scope.spec.spec import ScopeSpec


class SharedAiToolAdapter(AiToolAdapter):
    ID: ClassVar[str] = "shared"
    DISPLAY_NAME: ClassVar[str] = "Shared"
    EXECUTABLE: ClassVar[str] = "shared-ai-tool"
    CAPABILITIES: ClassVar[FrozenSet[AdapterCapability]] = frozenset(AdapterCapability)

    TIER_MODELS: ClassVar[Dict[AgentTier, str]] = {
        AgentTier.STRONG: "big-model",
        AgentTier.MID: "mid-model",
        AgentTier.LIGHT: "small-model",
    }
    FORBIDDEN_ACTIONS: ClassVar[Tuple[str, ...]] = ("force-push", "delete-branch", "merge")

    ############################
    # Internal Helpers Methods #
    ############################

    def _target_path(self, kind: FileKind, name: str, scope: ScopeSpec) -> str:
        return "docs/target.md"

    def _files(self, config: HarnessConfig, scope: ScopeSpec) -> List[FileSpec]:
        return []

    def _headless_command(self, executable: str, request: AgentRequest, model: str) -> HeadlessCommand:
        return HeadlessCommand(arguments=[executable, model], working_folder=request.worktree)

    ############################
    # Publicly Exposed Methods #
    ############################

    def scopes(self) -> List[ScopeSpec]:
        return [ScopeSpec(name=AiToolScope.PROJECT, root=".", kinds=[FileKind.INSTRUCTIONS])]

    def instruction_files(self, root: Path) -> List[Path]:
        return []

    def lacks(self) -> List[Lack]:
        return []

    def read_output(self, stdout: str, stderr: str, exit_code: int) -> AgentOutput:
        return AgentOutput(text=stdout)
