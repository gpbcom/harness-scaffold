from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import ClassVar, Dict, FrozenSet, List, Optional, Sequence

# First-party imports
from hscaffold.adapters.ai.ai_tool_adapter import AiToolAdapter
from hscaffold.models.agent_runs.enums import AgentTier
from hscaffold.models.agent_runs.outputs.output import AgentOutput
from hscaffold.models.agent_runs.requests.request import AgentRequest
from hscaffold.models.ai_adapters.availabilities.availability import ToolAvailability
from hscaffold.models.ai_adapters.enums import AdapterCapability, FileKind
from hscaffold.models.ai_adapters.file_specs.file_spec import FileSpec
from hscaffold.models.ai_adapters.headless_commands.headless_command import HeadlessCommand
from hscaffold.models.ai_adapters.lacks.lack import Lack
from hscaffold.models.ai_adapters.scope_specs.scope_spec import ScopeSpec
from hscaffold.models.config.ai_tools.enums import AiToolScope
from hscaffold.models.config.harness_config.harness_config import HarnessConfig


class EchoAdapter(AiToolAdapter):
    """A real adapter that answers from what it was given and starts no process."""

    ID: ClassVar[str] = "claude-code"
    DISPLAY_NAME: ClassVar[str] = "Echo"
    EXECUTABLE: ClassVar[str] = "hscaffold-echo-tool"
    CAPABILITIES: ClassVar[FrozenSet[AdapterCapability]] = frozenset(
        {AdapterCapability.INSTRUCTIONS, AdapterCapability.AGENTS}
    )

    def __init__(
        self,
        specs: Sequence[FileSpec] = (),
        availability: Optional[ToolAvailability] = None,
        lacks: Sequence[Lack] = (),
    ) -> None:
        super().__init__()
        self.specs: List[FileSpec] = list(specs)
        self.availability = availability
        self.lack_list: List[Lack] = list(lacks)

    ############################
    # Internal Helpers Methods #
    ############################

    def _target_path(self, kind: FileKind, name: str, scope: ScopeSpec) -> str:
        return name

    def _files(self, config: HarnessConfig, scope: ScopeSpec) -> List[FileSpec]:
        return list(self.specs)

    def _tier_models(self) -> Dict[AgentTier, str]:
        return {AgentTier.STRONG: "echo-big", AgentTier.MID: "echo-mid", AgentTier.LIGHT: "echo-small"}

    def _version(self, executable: str) -> Optional[str]:
        return "1.0.0"

    def _headless_command(self, executable: str, request: AgentRequest, model: str) -> HeadlessCommand:
        return HeadlessCommand(arguments=[executable, model], working_folder=request.worktree)

    ############################
    # Publicly Exposed Methods #
    ############################

    def scopes(self) -> List[ScopeSpec]:
        project_kinds = list(FileKind)
        global_kinds = [kind for kind in FileKind if kind not in ScopeSpec.REPOSITORY_ONLY_KINDS]
        return [
            ScopeSpec(name=AiToolScope.PROJECT, root=".", kinds=project_kinds),
            ScopeSpec(name=AiToolScope.GLOBAL, root="~", kinds=global_kinds),
        ]

    def instruction_files(self, root: Path) -> List[Path]:
        return []

    def lacks(self) -> List[Lack]:
        return list(self.lack_list)

    def read_output(self, stdout: str, stderr: str, exit_code: int) -> AgentOutput:
        return AgentOutput(text=stdout)

    def forbidden_actions(self) -> List[str]:
        return []

    def check_available(self) -> ToolAvailability:
        if self.availability is not None:
            return self.availability
        return ToolAvailability(installed=True, version="1.0.0", headless=True)
