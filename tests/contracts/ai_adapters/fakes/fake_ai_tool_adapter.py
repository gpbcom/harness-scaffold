from __future__ import annotations

# Standard library imports
import json
import subprocess
from pathlib import Path
from typing import ClassVar, Dict, FrozenSet, List, Optional

# First-party imports
from hscaffold.adapters.ai.ai_tool_adapter import AiToolAdapter
from hscaffold.models.agent_runs.enums import AgentTier
from hscaffold.models.agent_runs.outputs.output import AgentOutput
from hscaffold.models.agent_runs.requests.request import AgentRequest
from hscaffold.models.ai_adapters.enums import AdapterCapability, FileKind
from hscaffold.models.ai_adapters.exceptions import SEAdapterOutputUnreadable
from hscaffold.models.ai_adapters.file_specs.file_spec import FileSpec
from hscaffold.models.ai_adapters.headless_commands.headless_command import HeadlessCommand
from hscaffold.models.ai_adapters.lacks.lack import Lack
from hscaffold.models.ai_adapters.scope_specs.scope_spec import ScopeSpec
from hscaffold.models.config.ai_tools.enums import AiToolScope
from hscaffold.models.config.harness_config.harness_config import HarnessConfig


class FakeAiToolAdapter(AiToolAdapter):
    """A complete adapter for a tool that does not exist: the contract suite's reference.

    Attributes:
        ID (str): ``fake``.
        DISPLAY_NAME (str): ``Fake``.
        EXECUTABLE (str): ``fake-ai-tool``.
        CAPABILITIES (FrozenSet[AdapterCapability]): Every capability but hooks.
    """

    ID: ClassVar[str] = "fake"
    DISPLAY_NAME: ClassVar[str] = "Fake"
    EXECUTABLE: ClassVar[str] = "fake-ai-tool"
    CAPABILITIES: ClassVar[FrozenSet[AdapterCapability]] = frozenset(
        capability for capability in AdapterCapability if capability != AdapterCapability.HOOKS
    )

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

    def _version(self, executable: str) -> Optional[str]:
        done = subprocess.run([executable, "--version"], capture_output=True, text=True, timeout=30, check=False)
        return done.stdout.strip() or None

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
        return [
            Lack(
                capability=AdapterCapability.HOOKS,
                replacement="The engine runs the format and check commands at the end of each agent's run.",
                message="The fake tool has no hooks.",
            )
        ]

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
