from __future__ import annotations

# Standard library imports
import sys
from logging import Logger, getLogger
from typing import ClassVar, Dict, FrozenSet, List, Optional

# First-party imports
from hscaffold.extension.adapter.ai.tool import AiToolAdapter
from hscaffold.model.extension.adapter.ai.enums import AdapterCapability, FileKind
from hscaffold.model.extension.adapter.ai.headless.command.command import HeadlessCommand
from hscaffold.model.extension.adapter.ai.lack.lack import Lack
from hscaffold.model.extension.adapter.ai.run.enums import AgentTier
from hscaffold.model.extension.adapter.ai.run.output.output import AgentOutput
from hscaffold.model.extension.adapter.ai.run.request.request import AgentRequest
from hscaffold.model.extension.adapter.ai.scope.spec.spec import ScopeSpec
from tests.engine.orchestrator.run.agent.stand_in_output import StandInOutputReader


class StandInAiToolAdapter(AiToolAdapter[StandInOutputReader]):
    """An adapter that runs a Python script as its tool, with the prompt on its standard input.

    Attributes:
        ID (ClassVar[str]): ``stand-in``.
        DISPLAY_NAME (ClassVar[str]): ``Stand-in Tool``.
        EXECUTABLE (ClassVar[str]): The Python interpreter.
        CAPABILITIES (ClassVar[FrozenSet[AdapterCapability]]): Every capability, set per instance.
        script (str): The Python source the tool runs.
        lack_capabilities (List[AdapterCapability]): The capabilities the tool reports as lacking.
        tier_models (Dict[AgentTier, str]): The model of each tier.
        output_reader (StandInOutputReader): The reader of the output.
        logger (Logger): Logger instance.
    """

    ID: ClassVar[str] = "stand-in"
    DISPLAY_NAME: ClassVar[str] = "Stand-in Tool"
    EXECUTABLE: ClassVar[str] = sys.executable
    CAPABILITIES: ClassVar[FrozenSet[AdapterCapability]] = frozenset(AdapterCapability)

    def __init__(
        self,
        script: str = "print('{}')",
        executable: Optional[str] = None,
        with_headless: bool = True,
        lack_capabilities: Optional[List[AdapterCapability]] = None,
        tier_models: Optional[Dict[AgentTier, str]] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        super().__init__(executable if executable is not None else sys.executable)
        self.logger = logger if logger else getLogger(__name__)
        self.script = script
        capabilities = frozenset(
            capability for capability in AdapterCapability if with_headless or capability != AdapterCapability.HEADLESS
        )
        self.__dict__["CAPABILITIES"] = capabilities
        self.lack_capabilities = list(lack_capabilities) if lack_capabilities is not None else []
        self.tier_models = (
            dict(tier_models)
            if tier_models is not None
            else {AgentTier.STRONG: "big-model", AgentTier.MID: "mid-model", AgentTier.LIGHT: "small-model"}
        )
        self.output_reader = StandInOutputReader()

    def _target_path(self, kind: FileKind, name: str, scope: ScopeSpec) -> str:
        return f"{name}.md"

    def _tier_models(self) -> Dict[AgentTier, str]:
        return dict(self.tier_models)

    def _headless_command(self, executable: str, request: AgentRequest, model: str) -> HeadlessCommand:
        return self._headless([executable, "-c", self.script], request, request.prompt)

    def lacks(self) -> List[Lack]:
        return [
            Lack(capability=capability, replacement=f"A replacement of {capability.value}.", message="It is missing.")
            for capability in self.lack_capabilities
        ]

    def read_output(self, stdout: str, stderr: str, exit_code: int) -> AgentOutput:
        return self.output_reader.read(stdout, stderr, exit_code)

    async def _version(self, executable: str) -> Optional[str]:
        return "1.0.0"
