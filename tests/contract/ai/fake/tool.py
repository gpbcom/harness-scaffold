from __future__ import annotations

# Standard library imports
import json
from logging import Logger
from pathlib import Path
from typing import ClassVar, Dict, FrozenSet, List, Optional, Tuple

# First-party imports
from hscaffold.extension.adapter.ai.common.output.output import AgentsMdOutputReader
from hscaffold.extension.adapter.ai.tool import AiToolAdapter
from hscaffold.extension.adapter.ai.version.factory.factory import ToolVersionProbeFactory
from hscaffold.model.core.config.ai.tool.enums import AiToolScope
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.extension.adapter.ai.desktop.desktop import DesktopProfile
from hscaffold.model.extension.adapter.ai.enums import AdapterCapability, FileKind
from hscaffold.model.extension.adapter.ai.exception import SEAdapterOutputUnreadable
from hscaffold.model.extension.adapter.ai.file.spec.spec import FileSpec
from hscaffold.model.extension.adapter.ai.headless.command.command import HeadlessCommand
from hscaffold.model.extension.adapter.ai.lack.lack import Lack
from hscaffold.model.extension.adapter.ai.run.enums import AgentTier
from hscaffold.model.extension.adapter.ai.run.output.output import AgentOutput
from hscaffold.model.extension.adapter.ai.run.request.request import AgentRequest
from hscaffold.model.extension.adapter.ai.scope.spec.spec import ScopeSpec


class FakeAiToolAdapter(AiToolAdapter):
    """A complete adapter for a tool that does not exist: the contract suite's reference.

    Attributes:
        ID (str): ``fake``.
        DISPLAY_NAME (str): ``Fake``.
        EXECUTABLE (str): ``fake-ai-tool``.
        CAPABILITIES (FrozenSet[AdapterCapability]): Every capability but hooks and rate-limit-answer.
        LACKS (Tuple[Tuple[AdapterCapability, str, str], ...]): The lacks of hooks and of rate-limit-answer.
        output_reader (AgentsMdOutputReader): A reader that tells no rate-limit answer, since ``read_output`` is
            the fake's own.

    Notes:
        - The rate-limit rows are picked out of ``AdapterCapability`` by value.
    """

    ID: ClassVar[str] = "fake"
    DISPLAY_NAME: ClassVar[str] = "Fake"
    EXECUTABLE: ClassVar[str] = "fake-ai-tool"
    CAPABILITIES: ClassVar[FrozenSet[AdapterCapability]] = frozenset(
        capability
        for capability in AdapterCapability
        if capability not in (AdapterCapability.HOOKS, "rate-limit-answer")
    )
    LACKS: ClassVar[Tuple[Tuple[AdapterCapability, str, str], ...]] = (
        (
            AdapterCapability.HOOKS,
            "The engine runs the format and check commands at the end of each agent's run.",
            "The fake tool has no hooks.",
        ),
        *(
            (
                capability,
                "A rate-limited run ends as a failed run, and no hold is reported from the tool.",
                "Fake does not tell a rate-limit answer. A rate-limited run ends as a failed run, "
                "and no hold is reported from the tool.",
            )
            for capability in AdapterCapability
            if capability == "rate-limit-answer"
        ),
    )

    def __init__(self, executable: Optional[str] = None, logger: Optional[Logger] = None) -> None:
        super().__init__(executable, logger)
        self.output_reader = AgentsMdOutputReader()

    def _target_path(self, kind: FileKind, name: str, scope: ScopeSpec) -> str:
        return f".fake/{kind.value}/{name}"

    def _files(self, config: HarnessConfig, scope: ScopeSpec) -> List[FileSpec]:
        return [
            FileSpec(
                kind=kind,
                path=self._target_path(kind, "main", scope),
                template=f"fake/{kind.value}",
                template_version="1",
                repository_only=kind in ScopeSpec.REPOSITORY_ONLY_KINDS,
            )
            for kind in scope.kinds
        ]

    def _tier_models(self) -> Dict[AgentTier, str]:
        return {tier: "fake-model" for tier in AgentTier}

    def _headless_command(self, executable: str, request: AgentRequest, model: str) -> HeadlessCommand:
        tools = [tool.value for tool in request.tools]
        return HeadlessCommand(
            arguments=[executable, "--model", model, "--tools", ",".join(tools)],
            environment={},
            working_folder=request.worktree,
            stdin_text=request.prompt,
        )

    def scopes(self) -> List[ScopeSpec]:
        return [
            ScopeSpec(name=AiToolScope.PROJECT, root=".", kinds=list(FileKind)),
            ScopeSpec(
                name=AiToolScope.GLOBAL,
                root="~/.fake",
                kinds=[kind for kind in FileKind if kind not in ScopeSpec.REPOSITORY_ONLY_KINDS],
            ),
        ]

    def instruction_files(self, root: Path) -> List[Path]:
        return [path for path in (root / "FAKE.md", root / ".fake") if path.exists()]

    def lacks(self) -> List[Lack]:
        return self._lacks_of(self.LACKS)

    def desktop_profile(self) -> DesktopProfile:
        return DesktopProfile(
            plugin_manifest=".fake/plugin.json",
            mcp_file=".fake/mcp.json",
            notify_event="notification",
            scheduler="fake-scheduler",
            conversation_commands=["fake-ai-tool --resume"],
        )

    def read_output(self, stdout: str, stderr: str, exit_code: int) -> AgentOutput:
        try:
            data = json.loads(stdout)
        except ValueError as error:
            raise SEAdapterOutputUnreadable(self.ID, "The output is not JSON.", "Run the agent again.") from error
        if not isinstance(data, dict):
            raise SEAdapterOutputUnreadable(self.ID, "The output is not a JSON object.", "Run the agent again.")
        return AgentOutput.model_validate(data)

    def forbidden_actions(self) -> List[str]:
        return ["git-commit", "git-push"]

    async def _version(self, executable: str) -> Optional[str]:
        probe = ToolVersionProbeFactory(executable, "--version", 30).create()
        await probe.execute()
        return probe.version
