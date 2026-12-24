from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import ClassVar, FrozenSet, List, Tuple

# First-party imports
from hscaffold.extension.adapter.ai.tool import AiToolAdapter
from hscaffold.model.core.config.ai.tool.enums import AiToolScope
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.extension.adapter.ai.enums import AdapterCapability, FileKind
from hscaffold.model.extension.adapter.ai.file.spec.spec import FileSpec
from hscaffold.model.extension.adapter.ai.headless.command.command import HeadlessCommand
from hscaffold.model.extension.adapter.ai.run.output.output import AgentOutput
from hscaffold.model.extension.adapter.ai.run.request.request import AgentRequest
from hscaffold.model.extension.adapter.ai.scope.spec.spec import ScopeSpec


class CatalogAiTool(AiToolAdapter):
    """An adapter that reads the anthropic catalogue and passes the reasoning and the turn limit as arguments.

    Attributes:
        ID (ClassVar[str]): ``catalog-tool``.
        DISPLAY_NAME (ClassVar[str]): ``Catalog Tool``.
        EXECUTABLE (ClassVar[str]): ``catalog-ai-tool``.
        CAPABILITIES (ClassVar[FrozenSet[AdapterCapability]]): Every capability.
        PROJECT_KINDS (ClassVar[Tuple[FileKind, ...]]): ``instructions`` and ``skill``, so the adapter has a
            command form, though its one scope holds only the instructions.
        CATALOG_PROVIDER (ClassVar[str]): ``anthropic``.
        REASONING_ARGUMENTS (ClassVar[Tuple[str, ...]]): ``--effort`` and the value.
        TURN_ARGUMENTS (ClassVar[Tuple[str, ...]]): ``--max-turns`` and the value.
    """

    ID: ClassVar[str] = "catalog-tool"
    DISPLAY_NAME: ClassVar[str] = "Catalog Tool"
    EXECUTABLE: ClassVar[str] = "catalog-ai-tool"
    CAPABILITIES: ClassVar[FrozenSet[AdapterCapability]] = frozenset(AdapterCapability)
    PROJECT_KINDS: ClassVar[Tuple[FileKind, ...]] = (FileKind.INSTRUCTIONS, FileKind.SKILL)
    CATALOG_PROVIDER: ClassVar[str] = "anthropic"
    REASONING_ARGUMENTS: ClassVar[Tuple[str, ...]] = ("--effort", "{value}")
    TURN_ARGUMENTS: ClassVar[Tuple[str, ...]] = ("--max-turns", "{value}")

    ############################
    # Internal Helpers Methods #
    ############################

    def _target_path(self, kind: FileKind, name: str, scope: ScopeSpec) -> str:
        return "docs/target.md"

    def _files(self, config: HarnessConfig, scope: ScopeSpec) -> List[FileSpec]:
        return []

    def _headless_command(self, executable: str, request: AgentRequest, model: str) -> HeadlessCommand:
        return HeadlessCommand(
            arguments=[
                executable,
                "--model",
                model,
                *self._reasoning_arguments(request),
                *self._turn_arguments(request),
            ],
            working_folder=request.worktree,
        )

    ############################
    # Publicly Exposed Methods #
    ############################

    def scopes(self) -> List[ScopeSpec]:
        return [ScopeSpec(name=AiToolScope.PROJECT, root=".", kinds=[FileKind.INSTRUCTIONS])]

    def instruction_files(self, root: Path) -> List[Path]:
        return []

    def read_output(self, stdout: str, stderr: str, exit_code: int) -> AgentOutput:
        return AgentOutput(text=stdout)
