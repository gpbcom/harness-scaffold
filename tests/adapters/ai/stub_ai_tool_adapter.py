from __future__ import annotations

# Standard library imports
from logging import Logger
from pathlib import Path
from typing import ClassVar, Dict, FrozenSet, List, Optional, Union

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


class StubAiToolAdapter(AiToolAdapter):
    ID: ClassVar[str] = "stub"
    DISPLAY_NAME: ClassVar[str] = "Stub"
    EXECUTABLE: ClassVar[str] = "stub-ai-tool"
    CAPABILITIES: ClassVar[FrozenSet[AdapterCapability]] = frozenset(AdapterCapability)

    def __init__(
        self,
        executable: Optional[str] = None,
        scope_specs: Optional[List[ScopeSpec]] = None,
        file_specs: Optional[List[FileSpec]] = None,
        tier_models: Optional[Dict[AgentTier, str]] = None,
        lack_list: Optional[List[Lack]] = None,
        version_raises: bool = False,
        target: str = "docs/target.md",
        logger: Optional[Logger] = None,
    ) -> None:
        super().__init__(executable, logger)
        self.scope_specs = (
            scope_specs
            if scope_specs is not None
            else [ScopeSpec(name=AiToolScope.PROJECT, root=".", kinds=[FileKind.INSTRUCTIONS, FileKind.AGENT])]
        )
        self.file_specs = file_specs if file_specs is not None else []
        self.tier_models = (
            tier_models
            if tier_models is not None
            else {AgentTier.STRONG: "big-model", AgentTier.MID: "mid-model", AgentTier.LIGHT: "small-model"}
        )
        self.lack_list = lack_list if lack_list is not None else []
        self.version_raises = version_raises
        self.target = target
        self.received: List[Dict[str, Union[str, AgentRequest]]] = []

    ############################
    # Internal Helpers Methods #
    ############################

    def _target_path(self, kind: FileKind, name: str, scope: ScopeSpec) -> str:
        return self.target

    def _files(self, config: HarnessConfig, scope: ScopeSpec) -> List[FileSpec]:
        return list(self.file_specs)

    def _tier_models(self) -> Dict[AgentTier, str]:
        return dict(self.tier_models)

    def _version(self, executable: str) -> Optional[str]:
        if self.version_raises:
            raise OSError("The version cannot be read.")
        return "1.2.3"

    def _headless_command(self, executable: str, request: AgentRequest, model: str) -> HeadlessCommand:
        self.received.append({"executable": executable, "request": request, "model": model})
        return HeadlessCommand(arguments=[executable, model], working_folder=request.worktree)

    ############################
    # Publicly Exposed Methods #
    ############################

    def scopes(self) -> List[ScopeSpec]:
        return list(self.scope_specs)

    def instruction_files(self, root: Path) -> List[Path]:
        return []

    def lacks(self) -> List[Lack]:
        return list(self.lack_list)

    def read_output(self, stdout: str, stderr: str, exit_code: int) -> AgentOutput:
        return AgentOutput(text=stdout)

    def forbidden_actions(self) -> List[str]:
        return []
