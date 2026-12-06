from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import ClassVar, Dict, FrozenSet, List, Tuple

# First-party imports
from hscaffold.adapters.ai.ai_tool_adapter import AiToolAdapter
from hscaffold.models.agent_runs.enums import AgentTier
from hscaffold.models.agent_runs.outputs.output import AgentOutput
from hscaffold.models.agent_runs.requests.request import AgentRequest
from hscaffold.models.ai_adapters.enums import AdapterCapability, FileKind
from hscaffold.models.ai_adapters.file_specs.file_spec import FileSpec
from hscaffold.models.ai_adapters.headless_commands.headless_command import HeadlessCommand
from hscaffold.models.ai_adapters.lacks.lack import Lack
from hscaffold.models.ai_adapters.scope_specs.scope_spec import ScopeSpec
from hscaffold.models.config.ai_tools.enums import AiToolScope
from hscaffold.models.config.harness_config.harness_config import HarnessConfig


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
