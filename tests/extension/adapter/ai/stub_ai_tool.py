from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, FrozenSet, List, Optional, Union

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


class StubAiToolAdapter(AiToolAdapter):
    """An adapter whose every answer is set by the test, which records its headless commands and starts no process.

    Attributes:
        ID (ClassVar[str]): ``stub``.
        DISPLAY_NAME (ClassVar[str]): ``Stub``.
        EXECUTABLE (ClassVar[str]): ``stub-ai-tool``.
        CAPABILITIES (ClassVar[FrozenSet[AdapterCapability]]): Every capability.
        scope_specs (List[ScopeSpec]): The scopes ``scopes`` returns, the project scope with the instructions and
            the agents by default.
        file_specs (List[FileSpec]): The files ``_files`` returns, none by default.
        tier_models (Dict[AgentTier, str]): The model of each tier.
        lack_list (List[Lack]): The lacks ``lacks`` returns, none by default.
        version_raises (bool): Whether reading the version raises ``OSError``.
        target (str): The path ``_target_path`` gives every file.
        received (List[Dict[str, Union[str, AgentRequest]]]): The executable, request and model of each headless
            command built, in order.
        logger (Logger): Logger instance.
    """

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
        """Create the stub.

        Args:
            executable (Optional[str]): A name or a path of the executable, ``stub-ai-tool`` when ``None``.
            scope_specs (Optional[List[ScopeSpec]]): The scopes to declare, the project scope with the instructions
                and the agents when ``None``.
            file_specs (Optional[List[FileSpec]]): The files to list, none when ``None``.
            tier_models (Optional[Dict[AgentTier, str]]): The model of each tier, ``big-model``, ``mid-model`` and
                ``small-model`` when ``None``.
            lack_list (Optional[List[Lack]]): The lacks to report, none when ``None``.
            version_raises (bool): Whether reading the version raises ``OSError``.
            target (str): The path every file is given.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        super().__init__(executable)
        self.logger = logger if logger else getLogger(__name__)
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
        """Give every file the same path.

        Args:
            kind (FileKind): The kind of file, not read.
            name (str): The name of the file, not read.
            scope (ScopeSpec): The scope the file is for, not read.

        Returns:
            str: ``target``.
        """
        return self.target

    def _files(self, config: HarnessConfig, scope: ScopeSpec) -> List[FileSpec]:
        """List the files the test gave, whatever the scope.

        Args:
            config (HarnessConfig): The configuration of the harness, not read.
            scope (ScopeSpec): The scope to generate for, not read.

        Returns:
            List[FileSpec]: A copy of ``file_specs``.
        """
        return list(self.file_specs)

    def _tier_models(self) -> Dict[AgentTier, str]:
        """Map each tier to the model the test gave.

        Returns:
            Dict[AgentTier, str]: A copy of ``tier_models``.
        """
        return dict(self.tier_models)

    def _headless_command(self, executable: str, request: AgentRequest, model: str) -> HeadlessCommand:
        """Record the headless command asked for and build it.

        Args:
            executable (str): The full path of the executable.
            request (AgentRequest): The request to run.
            model (str): The model of the request's tier.

        Returns:
            HeadlessCommand: The executable and the model, run in the request's worktree.
        """
        self.received.append({"executable": executable, "request": request, "model": model})
        return HeadlessCommand(arguments=[executable, model], working_folder=request.worktree)

    async def _version(self, executable: str) -> Optional[str]:
        """Give a fixed version without running the executable.

        Args:
            executable (str): The resolved executable, not run.

        Returns:
            Optional[str]: ``1.2.3``.

        Raises:
            OSError: When ``version_raises`` is set, as an executable that cannot start would.
        """
        if self.version_raises:
            raise OSError("The version cannot be read.")
        return "1.2.3"

    ############################
    # Publicly Exposed Methods #
    ############################

    def scopes(self) -> List[ScopeSpec]:
        """List the scopes the test gave.

        Returns:
            List[ScopeSpec]: A copy of ``scope_specs``.
        """
        return list(self.scope_specs)

    def instruction_files(self, root: Path) -> List[Path]:
        """List no instruction file, as the stub reads no folder.

        Args:
            root (Path): The folder to look in, not read.

        Returns:
            List[Path]: An empty list.
        """
        return []

    def lacks(self) -> List[Lack]:
        """List the lacks the test gave.

        Returns:
            List[Lack]: A copy of ``lack_list``.
        """
        return list(self.lack_list)

    def read_output(self, stdout: str, stderr: str, exit_code: int) -> AgentOutput:
        """Read the standard output as the answer text.

        Args:
            stdout (str): The standard output of the tool.
            stderr (str): The standard error of the tool, not read.
            exit_code (int): The exit code of the tool, not read.

        Returns:
            AgentOutput: The standard output as the text, with no result and no tokens.
        """
        return AgentOutput(text=stdout)

    def forbidden_actions(self) -> List[str]:
        """List no forbidden action.

        Returns:
            List[str]: An empty list.
        """
        return []
