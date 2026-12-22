from __future__ import annotations

# Standard library imports
import json
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Optional

# First-party imports
from hscaffold.core.exception.base_exceptions import SEException
from hscaffold.model.module.board.claim.register.register import ClaimRegister
from hscaffold.module.board.claim.exception import SEClaimFileInvalid, SEClaimFileUnwritable


class ClaimFile:
    """Read and write the untracked claims file, ``<git-dir>/hscaffold/claims.json`` (E-F9-03).

    Attributes:
        FOLDER (ClassVar[str]): The folder of the file, in the Git folder.
        NAME (ClassVar[str]): The name of the file.
        GIT_DIR_PREFIX (ClassVar[str]): The prefix of the line of a ``.git`` file that names the Git folder.
        root (Path): The root of the project.
        logger (Logger): Logger instance.

    Notes:
        - The bytes written are the same on every system: UTF-8 with LF line ends.
        - **The file is never tracked**, since it lives in the Git folder.
        - **No content is ever logged or quoted in an error**, only the path and the type of the error.
    """

    FOLDER: ClassVar[str] = "hscaffold"
    NAME: ClassVar[str] = "claims.json"
    GIT_DIR_PREFIX: ClassVar[str] = "gitdir:"

    def __init__(self, root: Path, logger: Optional[Logger] = None) -> None:
        """Create the file handle.

        Args:
            root (Path): The root of the project.
            logger (Optional[Logger]): Logger to use. A logger named after the module is created when omitted.
        """
        self.root = root
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _git_dir(self) -> Path:
        """Find the Git folder of the project.

        Returns:
            Path: ``root/.git`` when it is a folder, else the folder of its ``gitdir:`` line, resolved against the root.
        """
        dot_git = self.root / ".git"
        if dot_git.is_file():
            try:
                text = dot_git.read_text(encoding="utf-8")
            except OSError as error:
                self.logger.warning("Git file %s cannot be read: %s.", dot_git, type(error).__name__)
                return dot_git
            for line in text.splitlines():
                if line.startswith(self.GIT_DIR_PREFIX):
                    target = Path(line[len(self.GIT_DIR_PREFIX) :].strip())
                    self.logger.debug("Git folder of %s is %s.", self.root, target)
                    return target if target.is_absolute() else self.root / target
        return dot_git

    ############################
    # Publicly Exposed Methods #
    ############################

    def path(self) -> Path:
        """Return the path of the claims file.

        Returns:
            Path: ``<git-dir>/hscaffold/claims.json``.
        """
        return self._git_dir() / self.FOLDER / self.NAME

    def read(self) -> ClaimRegister:
        """Read the claims file.

        Returns:
            ClaimRegister: The register, empty when the file is missing.

        Raises:
            SEClaimFileInvalid: If the file cannot be read, is not JSON or does not validate.
        """
        path = self.path()
        if not path.is_file():
            self.logger.debug("No claims file at %s.", path)
            return ClaimRegister()
        try:
            text = path.read_text(encoding="utf-8")
            register = ClaimRegister.model_validate(json.loads(text))
        except (OSError, ValueError, SEException) as error:
            self.logger.error("Claims file %s is invalid: %s.", path, type(error).__name__)
            raise SEClaimFileInvalid(
                f"{self.NAME} cannot be read: {type(error).__name__}.",
                "Fix the file, or delete it to start with no claim.",
            ) from error
        self.logger.info("Read %d claims from %s.", len(register.claims), path)
        return register

    def write(self, register: ClaimRegister) -> None:
        """Write the claims file, creating its folders.

        Args:
            register (ClaimRegister): The register to write.

        Raises:
            SEClaimFileUnwritable: If the file cannot be written.
        """
        path = self.path()
        data = register.model_dump(mode="json", by_alias=True)
        text = json.dumps(data, indent=2, ensure_ascii=False, sort_keys=True) + "\n"
        try:
            path.parent.mkdir(parents=True, exist_ok=True)
            with path.open("w", encoding="utf-8", newline="\n") as handle:
                handle.write(text)
        except OSError as error:
            self.logger.error("Claims file %s cannot be written: %s.", path, type(error).__name__)
            raise SEClaimFileUnwritable(
                f"{self.NAME} cannot be written: {type(error).__name__}.",
                "Check that the Git folder is writable.",
            ) from error
        self.logger.info("Wrote %d claims to %s.", len(register.claims), path)
