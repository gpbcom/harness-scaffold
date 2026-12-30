from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import ClassVar, Dict, FrozenSet, List, Optional, Tuple

# First-party imports
from hscaffold.extension.adapter.ai.tool import AiToolAdapter
from hscaffold.model.core.agent.definition.definition import AgentDefinition
from hscaffold.model.core.agent.pack.pack import AgentPack
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.core.skill.catalog.catalog import HarnessCommandCatalog
from hscaffold.model.core.skill.command.command import HarnessCommand
from hscaffold.model.core.skill.command.enums import CommandKind
from hscaffold.model.core.skill.definition.definition import SkillDefinition
from hscaffold.model.extension.adapter.ai.enums import AdapterCapability, FileKind
from hscaffold.model.extension.adapter.ai.file.spec.spec import FileSpec
from hscaffold.model.extension.adapter.ai.headless.command.command import HeadlessCommand
from hscaffold.model.extension.adapter.ai.run.enums import AgentKind, AgentTier, AgentTool
from hscaffold.model.extension.adapter.ai.run.output.output import AgentOutput
from hscaffold.model.extension.adapter.ai.run.request.request import AgentRequest
from hscaffold.model.extension.adapter.ai.scope.spec.spec import ScopeSpec


class PackAiTool(AiToolAdapter):
    """An adapter whose agent pack, skill pack and command catalogue are small ones built here.

    Attributes:
        ID (ClassVar[str]): ``pack-tool``.
        DISPLAY_NAME (ClassVar[str]): ``Pack Tool``.
        EXECUTABLE (ClassVar[str]): ``pack-ai-tool``.
        CAPABILITIES (ClassVar[FrozenSet[AdapterCapability]]): Every capability.
        PROJECT_KINDS (ClassVar[Tuple[FileKind, ...]]): The instructions, agents, skills and commands.
        TIER_MODELS (ClassVar[Dict[AgentTier, str]]): The model of each tier.
        TOOL_NAMES (ClassVar[Dict[AgentTool, Tuple[str, ...]]]): The tool's names of each generic tool, ``Edit``
            being shared by two of them.
        INVOCATION_SETTING (ClassVar[Optional[Tuple[str, str]]]): The setting that leaves a skill to the person.
        file_specs (List[FileSpec]): The files ``_files`` returns, none by default.
        command_catalog (HarnessCommandCatalog): ``tickets-run`` with side effects and ``board-show`` without.
    """

    ID: ClassVar[str] = "pack-tool"
    DISPLAY_NAME: ClassVar[str] = "Pack Tool"
    EXECUTABLE: ClassVar[str] = "pack-ai-tool"
    CAPABILITIES: ClassVar[FrozenSet[AdapterCapability]] = frozenset(AdapterCapability)
    PROJECT_KINDS: ClassVar[Tuple[FileKind, ...]] = (
        FileKind.INSTRUCTIONS,
        FileKind.AGENT,
        FileKind.SKILL,
        FileKind.COMMAND,
    )
    TIER_MODELS: ClassVar[Dict[AgentTier, str]] = {
        AgentTier.STRONG: "big-model",
        AgentTier.MID: "mid-model",
        AgentTier.LIGHT: "small-model",
    }
    TOOL_NAMES: ClassVar[Dict[AgentTool, Tuple[str, ...]]] = {
        AgentTool.READ: ("Read",),
        AgentTool.SEARCH: ("Grep", "Glob"),
        AgentTool.EDIT: ("Edit",),
        AgentTool.WRITE: ("Write", "Edit"),
        AgentTool.SHELL: ("Bash",),
    }
    INVOCATION_SETTING: ClassVar[Optional[Tuple[str, str]]] = ("disable-model-invocation", "true")

    def __init__(self, file_specs: Optional[List[FileSpec]] = None) -> None:
        super().__init__()
        self.file_specs = file_specs if file_specs is not None else []
        self.command_catalog = HarnessCommandCatalog(
            commands=[
                HarnessCommand.model_validate(
                    {
                        "name": "tickets-run",
                        "words": ["ticket", "run"],
                        "kind": CommandKind.PERSON,
                        "summary": "Run a ticket.",
                        "side-effects": True,
                    }
                ),
                HarnessCommand(name="board-show", words=["board"], kind=CommandKind.PERSON, summary="Show the board."),
            ]
        )

    ############################
    # Internal Helpers Methods #
    ############################

    def _target_path(self, kind: FileKind, name: str, scope: ScopeSpec) -> str:
        return f"{kind.value}/{name}.md"

    def _files(self, config: HarnessConfig, scope: ScopeSpec) -> List[FileSpec]:
        return list(self.file_specs)

    def _headless_command(self, executable: str, request: AgentRequest, model: str) -> HeadlessCommand:
        return HeadlessCommand(arguments=[executable, model], working_folder=request.worktree)

    ############################
    # Publicly Exposed Methods #
    ############################

    def agent_pack(self) -> AgentPack:
        return AgentPack(
            name="default",
            agents=[
                AgentDefinition(
                    kind=AgentKind.PLANNER,
                    description="Plans a ticket. Use when a ticket needs its plan.",
                    tier=AgentTier.STRONG,
                    tools=[AgentTool.READ, AgentTool.SEARCH],
                    handoff="The PLAN.md, awaiting approval.",
                    instructions="Plan the ticket.",
                ),
                AgentDefinition(
                    kind=AgentKind.IMPLEMENTER,
                    description="Implements a task. Use when a task is ready.",
                    tier=AgentTier.MID,
                    tools=[AgentTool.EDIT, AgentTool.WRITE, AgentTool.SHELL],
                    handoff="The changed files.",
                    instructions="Implement the task.",
                ),
            ],
        )

    def skill_pack(self) -> List[SkillDefinition]:
        return [
            SkillDefinition(name="interview", description="Interviews. Use when asked.", body="Ask."),
            SkillDefinition(name="release", description="Releases. Use when asked.", side_effects=True, body="Ship."),
        ]

    def instruction_files(self, root: Path) -> List[Path]:
        return []

    def read_output(self, stdout: str, stderr: str, exit_code: int) -> AgentOutput:
        return AgentOutput(text=stdout)
