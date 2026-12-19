from __future__ import annotations

# Standard library imports
import re
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional, Set, Tuple

# Third-party imports
import yaml
from yaml.nodes import MappingNode, Node, ScalarNode, SequenceNode

# First-party imports
from hscaffold.extension.pack.generic.proposal.source import ProposalSource
from hscaffold.model.core.config.language.enums import LanguageCommand
from hscaffold.model.extension.pack.relative.path.path import RelativePath
from hscaffold.model.extension.pack.toolchain.proposal.proposal import CommandProposal


class StepProposalSource(ProposalSource):
    """The source that proposes the commands of the steps of the CI files of a project.

    Attributes:
        WORKFLOWS_FOLDER (ClassVar[str]): The folder of the GitHub workflows.
        WORKFLOW_SUFFIXES (ClassVar[Tuple[str, ...]]): The suffixes of a workflow file.
        CI_FILES (ClassVar[Tuple[str, ...]]): The other CI files, read after the workflows.
        COMMAND_KEYS (ClassVar[Tuple[str, ...]]): The keys whose strings are lines of commands.
        FOLDER_KEY (ClassVar[str]): The key beside ``run`` that holds its working folder.
        WORDS (ClassVar[Tuple[Tuple[LanguageCommand, Tuple[str, ...]], ...]]): The words that name each command.
        SKIPPED_PROGRAMS (ClassVar[Tuple[str, ...]]): The programs whose lines are no project command.
        CHECK_WORD (ClassVar[str]): The word that makes a format line a check, not a format.
        VARIABLE (ClassVar[str]): The character that starts a variable, which a line may not hold.
        logger (Logger): Logger instance.

    Notes:
        - The files are read with ``yaml.compose``, so that each node has its line.
        - **No command text is logged**, only the file and the line.
    """

    WORKFLOWS_FOLDER: ClassVar[str] = ".github/workflows"
    WORKFLOW_SUFFIXES: ClassVar[Tuple[str, ...]] = (".yml", ".yaml")
    CI_FILES: ClassVar[Tuple[str, ...]] = (".gitlab-ci.yml", "bitbucket-pipelines.yml")
    COMMAND_KEYS: ClassVar[Tuple[str, ...]] = ("run", "script", "before_script")
    FOLDER_KEY: ClassVar[str] = "working-directory"
    WORDS: ClassVar[Tuple[Tuple[LanguageCommand, Tuple[str, ...]], ...]] = (
        (LanguageCommand.INSTALL, ("install", "restore")),
        (LanguageCommand.FORMAT, ("format", "fmt")),
        (LanguageCommand.LINT, ("lint", "clippy", "vet")),
        (LanguageCommand.TYPECHECK, ("typecheck", "type-check", "check-types")),
        (LanguageCommand.TEST, ("test", "tests")),
    )
    SKIPPED_PROGRAMS: ClassVar[Tuple[str, ...]] = ("sudo", "apt", "apt-get", "brew", "choco", "echo")
    CHECK_WORD: ClassVar[str] = "check"
    VARIABLE: ClassVar[str] = "$"

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the source.

        Args:
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        super().__init__()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _name(self, line: str) -> Optional[LanguageCommand]:
        """Name a line after the first command of the table whose word it holds.

        Args:
            line (str): One line of a script.

        Returns:
            Optional[LanguageCommand]: The command, or ``None`` when no word of the table is in the line.
        """
        for name, words in self.WORDS:
            for word in words:
                if re.search(r"(?<![A-Za-z0-9])" + re.escape(word) + r"(?![A-Za-z0-9])", line, re.IGNORECASE):
                    self.logger.debug("Named a line %s.", name.value)
                    return name
        self.logger.debug("A line holds no word of the table.")
        return None

    def _kept(self, line: str, name: LanguageCommand) -> bool:
        """Tell whether a line is a command to propose, before ``LanguageCommandConfig`` judges it.

        Args:
            line (str): One line of a script.
            name (LanguageCommand): The command the line was named after.

        Returns:
            bool: ``False`` for a line with a variable, a format check or a program that installs the system.
        """
        kept = (
            self.VARIABLE not in line
            and not (name == LanguageCommand.FORMAT and self.CHECK_WORD in line.lower())
            and line.split()[0] not in self.SKIPPED_PROGRAMS
        )
        self.logger.debug("A %s line is %s.", name.value, "kept" if kept else "left out")
        return kept

    def _folder(self, node: MappingNode) -> str:
        """Read the working folder beside a ``run`` key.

        Args:
            node (MappingNode): The mapping that holds the ``run`` key.

        Returns:
            str: The folder when it is relative and holds no variable, else ``.``.
        """
        for key, value in node.value:
            if isinstance(key, ScalarNode) and key.value == self.FOLDER_KEY and isinstance(value, ScalarNode):
                folder = value.value.strip()
                if self.VARIABLE not in folder and RelativePath().is_relative(folder, allow_root=True):
                    self.logger.debug("A step runs in the folder %s.", folder)
                    return folder
        self.logger.debug("A step runs in the project folder.")
        return "."

    def _lines(self, node: Node) -> List[Tuple[str, int]]:
        """List the lines of the strings under a key, with their 0-based line numbers.

        Args:
            node (Node): The value of a ``run``, ``script`` or ``before_script`` key.

        Returns:
            List[Tuple[str, int]]: Each non-blank line and its 0-based line of the file.
        """
        if isinstance(node, SequenceNode):
            found: List[Tuple[str, int]] = []
            for item in node.value:
                found.extend(self._lines(item))
            return found
        if not isinstance(node, ScalarNode):
            return []
        first = node.start_mark.line
        block = node.style in ("|", ">")
        found = []
        for index, line in enumerate(node.value.split("\n")):
            stripped = line.strip()
            if stripped and not stripped.startswith("#"):
                found.append((stripped, first + 1 + index if block else first))
        self.logger.debug("Found %d lines under a key.", len(found))
        return found

    def _walk(self, node: Node, file: str, seen: Set[int]) -> List[CommandProposal]:
        """Walk a node of a CI file and propose the commands of its steps, in file order.

        Args:
            node (Node): The node to walk.
            file (str): The relative path of the file.
            seen (Set[int]): The ids of the nodes already walked, which stops an alias that loops.

        Returns:
            List[CommandProposal]: The proposals found in the node.
        """
        if id(node) in seen:
            return []
        seen.add(id(node))
        found: List[CommandProposal] = []
        if isinstance(node, SequenceNode):
            for item in node.value:
                found.extend(self._walk(item, file, seen))
        elif isinstance(node, MappingNode):
            folder = self._folder(node)
            for key, value in node.value:
                if isinstance(key, ScalarNode) and key.value in self.COMMAND_KEYS:
                    found.extend(self._steps(value, file, folder))
                else:
                    found.extend(self._walk(value, file, seen))
        self.logger.debug("Walked a node of %s, found %d commands.", file, len(found))
        return found

    def _steps(self, node: Node, file: str, folder: str) -> List[CommandProposal]:
        """Propose the commands of the lines of one ``run`` or ``script`` value.

        Args:
            node (Node): The value of the key.
            file (str): The relative path of the file.
            folder (str): The working folder of the step.

        Returns:
            List[CommandProposal]: The proposals, in file order.
        """
        found: List[CommandProposal] = []
        for line, index in self._lines(node):
            name = self._name(line)
            if name is None or not self._kept(line, name):
                continue
            proposal = self._proposal(name, line, folder, file, index + 1)
            if proposal is not None:
                found.append(proposal)
        self.logger.debug("Proposed %d commands of %s.", len(found), file)
        return found

    def _read(self, folder: Path, file: str) -> List[CommandProposal]:
        """Propose the commands of one CI file.

        Args:
            folder (Path): The project folder.
            file (str): The relative path of the file.

        Returns:
            List[CommandProposal]: The proposals, or nothing for a file that is missing or cannot be parsed.
        """
        text = self._text(folder, file)
        if text is None:
            return []
        try:
            root = yaml.compose(text, Loader=yaml.SafeLoader)
        except yaml.YAMLError:
            self.logger.warning("Cannot parse %s: it is not valid YAML.", file)
            return []
        if root is None:
            return []
        found = self._walk(root, file, set())
        self.logger.debug("Read %s, found %d commands.", file, len(found))
        return found

    def _files(self, folder: Path) -> List[str]:
        """List the CI files to read, in order.

        Args:
            folder (Path): The project folder.

        Returns:
            List[str]: The workflows sorted by name, then the other CI files.
        """
        workflows = folder / self.WORKFLOWS_FOLDER
        names: List[str] = []
        if workflows.is_dir():
            names = sorted(path.name for path in workflows.iterdir() if path.suffix in self.WORKFLOW_SUFFIXES)
        files = [self.WORKFLOWS_FOLDER + "/" + name for name in names] + list(self.CI_FILES)
        self.logger.debug("Will read %d CI files if they exist.", len(files))
        return files

    ############################
    # Publicly Exposed Methods #
    ############################

    def find(self, folder: Path) -> List[CommandProposal]:
        """Find the commands of the steps of the CI files.

        Args:
            folder (Path): The project folder.

        Returns:
            List[CommandProposal]: The proposals, file by file, in file order.
        """
        proposals: List[CommandProposal] = []
        for file in self._files(folder):
            proposals.extend(self._read(folder, file))
        self.logger.info("Found %d commands from CI steps.", len(proposals))
        return proposals
