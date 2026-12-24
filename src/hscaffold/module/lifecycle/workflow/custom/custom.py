from __future__ import annotations

# Standard library imports
import os
import uuid
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Optional, Tuple

# Third-party imports
import yaml

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.theme.enums import LineKind
from hscaffold.engine.orchestrator.pack.check.check import WorkflowPackCheck
from hscaffold.engine.orchestrator.pack.file.file import WorkflowPackFile
from hscaffold.model.engine.orchestrator.pack.pack import WorkflowPack
from hscaffold.module.lifecycle.approval.approval import WriteApproval
from hscaffold.module.lifecycle.workflow.diagram.diagram import WorkflowDiagram
from hscaffold.module.lifecycle.workflow.exception import SEWorkflowPackExists


class CustomWorkflow:
    """The team's own workflow packs: copy a shipped one, check one and explain one (UC-F3-08).

    Attributes:
        FOLDER_PARTS (ClassVar[Tuple[str, ...]]): The parts of the folder of the team's packs, below the project root.
        COMMAND (ClassVar[str]): The command named when there is no terminal to confirm the write.
        QUESTION (ClassVar[str]): The question asked before a pack is written.
        root (Path): The project root.
        engine_version (Optional[str]): The running engine's version, ``None`` to read the installed one.
        console (TerminalConsole): The console everything is printed and asked through.
        approval (WriteApproval): The person's approval of the write.
        diagram (WorkflowDiagram): The drawer of the steps of a pack.
        logger (Logger): The logger of the flow.

    Notes:
        - **Nothing is written without the person's approval** (BR-F3-08), and a different file of the team is never
          overwritten.
        - No content of a pack is logged.
    """

    FOLDER_PARTS: ClassVar[Tuple[str, ...]] = (".hscaffold", "workflows")
    COMMAND: ClassVar[str] = "workflow new"
    QUESTION: ClassVar[str] = "Write the workflow pack {name} to {path}?"

    def __init__(
        self,
        root: Path,
        engine_version: Optional[str] = None,
        assume_yes: bool = False,
        console: Optional[TerminalConsole] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the flow.

        Args:
            root (Path): The project root.
            engine_version (Optional[str]): The running engine's version, the installed one by default.
            assume_yes (bool): Whether ``--yes`` was given.
            console (Optional[TerminalConsole]): The console, a new one by default.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.root = root
        self.engine_version = engine_version
        self.console = console if console else TerminalConsole()
        self.approval = WriteApproval(self.console, assume_yes)
        self.diagram = WorkflowDiagram()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _copy(self, source: str, name: str) -> WorkflowPack:
        """Read a shipped pack and give it another name.

        Args:
            source (str): The name of the shipped pack.
            name (str): The name of the copy.

        Returns:
            WorkflowPack: The validated copy.

        Raises:
            SEWorkflowPackMissing: If there is no shipped pack ``source``.
            SEWorkflowPackUnreadable: If the shipped packs cannot be read.
            SEWorkflowPackInvalid: If the shipped pack does not validate.
            SEWorkflowPackEngineExcluded: If the shipped pack does not run on this engine.
            SEWorkflowPackInvalidName: If ``name`` is not a kebab-case name.
        """
        shipped = WorkflowPackFile(version=self.engine_version).read(source)
        data = shipped.model_dump(mode="json", by_alias=True, exclude_none=True)
        self.logger.debug("Copying the pack %s.", source)
        return WorkflowPack.model_validate({**data, "name": name})

    def _render(self, pack: WorkflowPack) -> bytes:
        """Render a pack as the bytes of its file.

        Args:
            pack (WorkflowPack): The pack.

        Returns:
            bytes: The YAML text in UTF-8, with LF line ends and the keys in the order of the model.
        """
        data = pack.model_dump(mode="json", by_alias=True, exclude_none=True)
        self.logger.debug("Rendering the pack %s.", pack.name)
        return yaml.safe_dump(data, sort_keys=False, allow_unicode=True, line_break="\n").encode("utf-8")

    def _write(self, path: Path, data: bytes) -> None:
        """Write a file whole through a temporary file, creating its folder.

        Args:
            path (Path): The file to write.
            data (bytes): Its content.

        Notes:
            - The temporary file is removed when the write fails, and the error of the system propagates.
        """
        path.parent.mkdir(parents=True, exist_ok=True)
        temporary = path.with_name(f"{path.name}.{uuid.uuid4().hex[:8]}.tmp")
        try:
            temporary.write_bytes(data)
            os.replace(temporary, path)
        finally:
            temporary.unlink(missing_ok=True)
        self.logger.debug("Wrote %s.", path)

    ############################
    # Publicly Exposed Methods #
    ############################

    def folder(self) -> Path:
        """Give the folder of the team's packs.

        Returns:
            Path: The folder ``.hscaffold/workflows`` of the project.
        """
        return self.root.joinpath(*self.FOLDER_PARTS)

    def packs(self, name: str) -> WorkflowPackFile:
        """Give the reader of a pack: the project's file is read before the shipped pack.

        Args:
            name (str): The name of the pack.

        Returns:
            WorkflowPackFile: The reader of the project's folder when it holds the pack, else of the shipped packs.
        """
        team = WorkflowPackFile(folder=self.folder(), version=self.engine_version)
        if team.path(name).exists():
            self.logger.debug("The pack %s is the project's own.", name)
            return team
        self.logger.debug("The pack %s is looked for among the shipped packs.", name)
        return WorkflowPackFile(version=self.engine_version)

    def new(self, source: str = "default", name: Optional[str] = None) -> ExitCode:
        """Copy a shipped pack into the project, once the person approves.

        Args:
            source (str): The name of the shipped pack.
            name (Optional[str]): The name of the copy, ``source`` by default.

        Returns:
            ExitCode: ``FAILURE`` with no terminal and no ``--yes``, otherwise ``SUCCESS``.

        Raises:
            SEWorkflowPackExists: If a different file of that name is already there.
            SEWorkflowPackMissing: If there is no shipped pack ``source``.
            SEWorkflowPackUnreadable: If the shipped packs cannot be read.
            SEWorkflowPackInvalid: If the shipped pack does not validate.
            SEWorkflowPackEngineExcluded: If the shipped pack does not run on this engine.
            SEWorkflowPackInvalidName: If ``name`` is not a kebab-case name.
        """
        pack = self._copy(source, source if name is None else name)
        path = WorkflowPackFile(folder=self.folder()).path(pack.name)
        data = self._render(pack)
        if path.exists():
            if path.read_bytes() == data:
                self.logger.info("The pack %s is already at %s.", pack.name, path)
                self.console.line(LineKind.INFORMATION, "Already up to date.")
                return ExitCode.SUCCESS
            self.logger.error("A different pack file is already at %s.", path)
            raise SEWorkflowPackExists(
                f"A different workflow pack is already at {path}.",
                "Give another name, or remove the file first.",
            )
        answer = self.approval.confirm(self.QUESTION.format(name=pack.name, path=path))
        code = self.approval.settle(answer, self.COMMAND)
        if code is not None:
            self.logger.debug("The pack %s is not written.", pack.name)
            return code
        self._write(path, data)
        self.console.line(LineKind.DONE, f"Wrote the workflow pack {pack.name} to {path}.")
        self.logger.info("Wrote the workflow pack %s to %s.", pack.name, path)
        return ExitCode.SUCCESS

    def check(self, name: str = "default") -> ExitCode:
        """Check that a pack is valid, keeps every control of the person and is provider-neutral.

        Args:
            name (str): The name of the pack.

        Returns:
            ExitCode: ``SUCCESS``.

        Raises:
            SEWorkflowPackMissing: If there is no such pack.
            SEWorkflowPackUnreadable: If the pack or the words cannot be read.
            SEWorkflowPackStepKindUnknown: If a step names a kind the engine does not know.
            SEWorkflowPackInvalid: If the pack does not validate or removes a control of the person.
            SEWorkflowPackEngineExcluded: If the pack does not run on this engine.
            SEWorkflowPackCheckNotNeutral: If the pack names a provider, an AI coding tool or a model.
        """
        WorkflowPackCheck(packs=self.packs(name)).check(name)
        self.console.line(LineKind.DONE, f"The workflow pack {name} is valid.")
        self.logger.info("The workflow pack %s is valid.", name)
        return ExitCode.SUCCESS

    def explain(self, name: str = "default") -> ExitCode:
        """Print the diagram of the steps of a pack.

        Args:
            name (str): The name of the pack.

        Returns:
            ExitCode: ``SUCCESS``.

        Raises:
            SEWorkflowPackMissing: If there is no such pack.
            SEWorkflowPackUnreadable: If the pack cannot be read.
            SEWorkflowPackStepKindUnknown: If a step names a kind the engine does not know.
            SEWorkflowPackInvalid: If the pack does not validate or removes a control of the person.
            SEWorkflowPackEngineExcluded: If the pack does not run on this engine.

        Notes:
            - The lines are written unwrapped, so that the text stays valid Mermaid.
        """
        pack = self.packs(name).read(name)
        for line in self.diagram.draw(pack).splitlines():
            self.console.write(line)
        self.logger.info("Explained the workflow pack %s.", name)
        return ExitCode.SUCCESS
