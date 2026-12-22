from __future__ import annotations

# Standard library imports
import json
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Optional

# First-party imports
from hscaffold.core.exception.base_exceptions import SEException
from hscaffold.model.module.board.register.register import BoardRegister
from hscaffold.module.board.board.exception import SEBoardCreationFileInvalid, SEBoardCreationFileUnwritable


class BoardFile:
    """Read and write the tracked board file, ``.hscaffold/board.json`` (UC-F6-01, BR-F6-02).

    Attributes:
        PATH (ClassVar[str]): The path of the file, below the project root.
        root (Path): The root of the project.
        logger (Logger): Logger instance.

    Notes:
        - The bytes written are the same on every system: UTF-8 with LF line ends.
        - **No content is ever logged or quoted in an error**, only the path and the type of the error.
    """

    PATH: ClassVar[str] = ".hscaffold/board.json"

    def __init__(self, root: Path, logger: Optional[Logger] = None) -> None:
        """Create the file handle.

        Args:
            root (Path): The root of the project.
            logger (Optional[Logger]): Logger to use. A logger named after the module is created when omitted.
        """
        self.root = root
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def path(self) -> Path:
        """Return the path of the board file.

        Returns:
            Path: The root joined with ``PATH``.
        """
        return self.root / self.PATH

    def read(self) -> BoardRegister:
        """Read the board file, which never changes.

        Returns:
            BoardRegister: The register, empty when the file is missing.

        Raises:
            SEBoardCreationFileInvalid: If the file cannot be read, is not JSON or does not validate.
        """
        path = self.path()
        if not path.is_file():
            self.logger.debug("No board file at %s.", path)
            return BoardRegister()
        try:
            text = path.read_text(encoding="utf-8")
            register = BoardRegister.model_validate(json.loads(text))
        except (OSError, ValueError, SEException) as error:
            self.logger.error("Board file %s is invalid: %s.", path, type(error).__name__)
            raise SEBoardCreationFileInvalid(
                f"{self.PATH} cannot be read: {type(error).__name__}.",
                "Fix the file, or delete it to create the board again.",
            ) from error
        self.logger.info("Read %d items from %s.", len(register.items), path)
        return register

    def write(self, register: BoardRegister) -> None:
        """Write the board file, creating its folder.

        Args:
            register (BoardRegister): The register to write.

        Raises:
            SEBoardCreationFileUnwritable: If the file cannot be written.
        """
        path = self.path()
        text = json.dumps(register.model_dump(mode="json", by_alias=True), indent=2, ensure_ascii=False) + "\n"
        try:
            path.parent.mkdir(parents=True, exist_ok=True)
            with path.open("w", encoding="utf-8", newline="\n") as handle:
                handle.write(text)
        except OSError as error:
            self.logger.error("Board file %s cannot be written: %s.", path, type(error).__name__)
            raise SEBoardCreationFileUnwritable(
                f"{self.PATH} cannot be written: {type(error).__name__}.",
                "Check that the folder is writable.",
            ) from error
        self.logger.info("Wrote %d items to %s.", len(register.items), path)
