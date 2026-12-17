from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from re import Pattern
from re import compile as compile_pattern
from typing import ClassVar, Dict, List, Optional

# First-party imports
from hscaffold.core.file.text.text import TextFile
from hscaffold.module.ticket.exception import SETicketPlaceholderMissing


class PlaceholderFile:
    """A shipped text file whose ``{{name}}`` placeholders are filled in one pass.

    Attributes:
        PLACEHOLDER (ClassVar[Pattern[str]]): A ``{{name}}``, the name in kebab-case, spaces allowed inside the braces.
        text_file (TextFile): The reader of the file.
        logger (Logger): The logger of the file.

    Notes:
        - **No value is logged**, only the names of the placeholders.
    """

    PLACEHOLDER: ClassVar[Pattern[str]] = compile_pattern(r"\{\{\s*([a-z0-9]+(?:-[a-z0-9]+)*)\s*\}\}")

    def __init__(self, text_file: Optional[TextFile] = None, logger: Optional[Logger] = None) -> None:
        """Create the file filler.

        Args:
            text_file (Optional[TextFile]): The reader to use, a new one when ``None``.
            logger (Optional[Logger]): The logger to use, a module logger when ``None``.
        """
        self.text_file = text_file if text_file else TextFile()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def fill(self, path: Path, values: Dict[str, str]) -> str:
        """Read a file and replace each placeholder by its value, in one pass.

        Args:
            path (Path): The file to read.
            values (Dict[str, str]): The value of each placeholder, by name.

        Returns:
            str: The filled text. A value that holds a placeholder is not expanded again.

        Raises:
            SETicketPlaceholderMissing: When a placeholder has no value.
        """
        text = self.text_file.read(path)
        missing: List[str] = []

        for name in self.PLACEHOLDER.findall(text):
            if name not in values and name not in missing:
                missing.append(name)
        if missing:
            self.logger.error("The placeholders %s have no value.", ", ".join(missing))
            raise SETicketPlaceholderMissing(
                f"The placeholder {missing[0]} has no value in {path.name}.",
                "Give a value to every placeholder of the file.",
            )
        self.logger.debug("Filled %s.", path)
        return self.PLACEHOLDER.sub(lambda match: values[match.group(1)], text)
