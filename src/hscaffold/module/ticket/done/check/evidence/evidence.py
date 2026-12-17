from __future__ import annotations

# Standard library imports
import os
import re
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Optional, Sequence, Tuple

# First-party imports
from hscaffold.core.file.text.text import TextFile
from hscaffold.core.terminal.log.mask import SecretMask


class EvidenceFile:
    """The evidence file of one check of a ticket: its command, its exit code and its output, in plain text.

    Attributes:
        SUFFIX (ClassVar[str]): The suffix of an evidence file.
        SECRET_SUFFIXES (ClassVar[Tuple[str, ...]]): The endings of the names of the variables that hold a secret.
        SECRET_LENGTH_MIN (ClassVar[int]): The fewest characters of a value that is masked.
        ANSI_PATTERN (ClassVar[str]): The pattern of an ANSI escape sequence.
        NAME_PATTERN (ClassVar[str]): The pattern of the characters that a file name replaces by a dash.
        NONE (ClassVar[str]): The text written for a missing command or exit code.
        folder (Path): The ``tests-evidences`` folder of the ticket.
        mask (SecretMask): The mask applied to every text written.
        logger (Logger): The logger of the file.

    Notes:
        - **Nothing is logged but paths and counts**, never an output, a command or a value.
        - The keyring is never read, as it could ask the person for a password.
    """

    SUFFIX: ClassVar[str] = ".txt"
    SECRET_SUFFIXES: ClassVar[Tuple[str, ...]] = ("_TOKEN", "_SECRET", "_PASSWORD", "_API_KEY")
    SECRET_LENGTH_MIN: ClassVar[int] = 8
    ANSI_PATTERN: ClassVar[str] = r"\x1b\[[0-9;?]*[ -/]*[@-~]"
    NAME_PATTERN: ClassVar[str] = r"[^a-z0-9]+"
    NONE: ClassVar[str] = "none"

    def __init__(self, folder: Path, mask: Optional[SecretMask] = None, logger: Optional[Logger] = None) -> None:
        """Create the evidence file writer and register the secrets of the environment.

        Args:
            folder (Path): The ``tests-evidences`` folder of the ticket.
            mask (Optional[SecretMask]): The mask to use, a new one when ``None``.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.folder = folder
        self.mask = mask if mask else SecretMask()
        self.logger = logger if logger else getLogger(__name__)
        for name, value in os.environ.items():
            if name.endswith(self.SECRET_SUFFIXES) and len(value) >= self.SECRET_LENGTH_MIN:
                self.mask.register(value)

    ############################
    # Publicly Exposed Methods #
    ############################

    def path(self, name: str) -> Path:
        """Give the file of a check.

        Args:
            name (str): The name of the check.

        Returns:
            Path: The folder, then the name in kebab case, then the suffix.
        """
        stem = re.sub(self.NAME_PATTERN, "-", name.lower())
        self.logger.debug("Gave the evidence file %s%s.", stem, self.SUFFIX)
        return self.folder / f"{stem}{self.SUFFIX}"

    def clean(self, text: str) -> str:
        """Remove the ANSI codes of a text, then mask its secrets.

        Args:
            text (str): The text, an output for instance.

        Returns:
            str: The plain, masked text.
        """
        self.logger.debug("Cleaned a text of %d characters.", len(text))
        return self.mask.mask(re.sub(self.ANSI_PATTERN, "", text))

    def write(self, name: str, command: Sequence[str], exit_code: Optional[int], output: str) -> Path:
        """Write the evidence of a check, replacing the earlier one.

        Args:
            name (str): The name of the check.
            command (Sequence[str]): The arguments of the command, possibly none.
            exit_code (Optional[int]): The exit code, or ``None``.
            output (str): The output of the command.

        Returns:
            Path: The file written.
        """
        path = self.path(name)
        arguments = " ".join(command) if command else self.NONE
        code = self.NONE if exit_code is None else str(exit_code)
        text = f"Check: {name}\nCommand: {arguments}\nExit code: {code}\n\n{output}"
        text = self.clean(text)
        TextFile().write(path, text)
        self.logger.info("Wrote the evidence of a check to %s, %d characters.", path, len(text))
        return path
