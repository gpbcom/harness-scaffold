from __future__ import annotations

# Standard library imports
from abc import ABC, abstractmethod
from logging import Logger, getLogger
from pathlib import Path
from typing import List, Optional

# Third-party imports
from pydantic import ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.core.config.language.command.config import LanguageCommandConfig
from hscaffold.model.core.config.language.enums import LanguageCommand
from hscaffold.model.extension.pack.toolchain.proposal.proposal import CommandProposal


class ProposalSource(ABC):
    """A reader of one kind of file of an existing project, which proposes the commands it finds there.

    Attributes:
        logger (Logger): Logger instance.

    Notes:
        - **A source only reads, and never raises**: a missing file gives nothing, and a file that cannot be read or
          parsed, or a link that leaves the folder, is a ``WARNING`` with its path and gives nothing.
        - **No command text is ever logged**, only the file and the line, since a command may hold a secret.
    """

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the source.

        Args:
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _file(self, folder: Path, relative: str) -> Optional[Path]:
        """Find a regular file of the folder, never one a link takes out of it.

        Args:
            folder (Path): The project folder.
            relative (str): The path of the file in the folder, with forward slashes.

        Returns:
            Optional[Path]: The file, or ``None`` when it is missing, is no file or leaves the folder.
        """
        path = folder / relative
        try:
            if not path.is_file():
                return None
            inside = path.resolve().is_relative_to(folder.resolve())
        except OSError as error:
            self.logger.warning("Cannot look at %s: %s.", relative, type(error).__name__)
            return None
        if not inside:
            self.logger.warning("Skipped %s: it is a link that leaves the project folder.", relative)
            return None
        self.logger.debug("Found %s.", relative)
        return path

    def _text(self, folder: Path, relative: str) -> Optional[str]:
        """Read a file of the folder as UTF-8.

        Args:
            folder (Path): The project folder.
            relative (str): The path of the file in the folder, with forward slashes.

        Returns:
            Optional[str]: The text, or ``None`` when the file is missing, leaves the folder or cannot be read.
        """
        path = self._file(folder, relative)
        if path is None:
            return None
        try:
            return path.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError) as error:
            self.logger.warning("Cannot read %s: %s.", relative, type(error).__name__)
            return None

    def _proposal(
        self, name: LanguageCommand, command: str, working_folder: str, file: str, line: int
    ) -> Optional[CommandProposal]:
        """Build one proposal, unless the command or its folder is refused.

        Args:
            name (LanguageCommand): The command's name.
            command (str): The command line.
            working_folder (str): The relative folder the command runs in.
            file (str): The relative path of the file it was found in.
            line (int): The line of that file it was found on.

        Returns:
            Optional[CommandProposal]: The proposal, or ``None`` when ``LanguageCommandConfig`` refuses the line.
        """
        try:
            LanguageCommandConfig(command=command, working_folder=working_folder)
            proposal = CommandProposal(name=name, command=command, working_folder=working_folder, file=file, line=line)
        except (SEInvalidModelException, ValidationError):
            self.logger.debug("Left out a %s command of %s, line %d: it is refused.", name.value, file, line)
            return None
        return proposal

    ############################
    # Publicly Exposed Methods #
    ############################

    @abstractmethod
    def find(self, folder: Path) -> List[CommandProposal]:
        """Find the commands of the files this source reads.

        Args:
            folder (Path): The project folder.

        Returns:
            List[CommandProposal]: The proposals, in the order they were found.
        """
