from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import List, Optional

# First-party imports
from bootstrap_harness.specs.models.spec_id_citation import SpecIdCitation
from bootstrap_harness.specs.models.spec_id_file import SpecIdFile
from bootstrap_harness.specs.spec_id_index import SpecIdIndex
from bootstrap_harness.specs.spec_id_parser import SpecIdParser


class SpecIdScanner:
    """Finds the specification IDs written in a file.

    Attributes:
        index (SpecIdIndex): Resolves each ID to its page.
        parser (SpecIdParser): Holds the pattern of an ID, the one the index reads.
        logger (Logger): Logger instance.

    Notes:
        **A file that cannot be read raises its ``OSError`` or ``UnicodeDecodeError``**: the caller decides what
        it means.
    """

    def __init__(
        self, index: SpecIdIndex, parser: Optional[SpecIdParser] = None, logger: Optional[Logger] = None
    ) -> None:
        """Create the scanner.

        Args:
            index (SpecIdIndex): Resolves each ID to its page.
            parser (Optional[SpecIdParser]): Reads the IDs. Defaults to the index's.
            logger (Optional[Logger]): Logger instance.
        """
        self.index = index
        self.parser = parser if parser else index.parser
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _relative(self, path: Path) -> str:
        """Return a path relative to the root in POSIX form, or as given when it is outside.

        Args:
            path (Path): The path.

        Returns:
            str: The path to report.
        """
        try:
            return path.resolve().relative_to(self.index.root).as_posix()
        except ValueError:
            return str(path)

    ############################
    # Publicly Exposed Methods #
    ############################

    def scan(self, path: Path) -> SpecIdFile:
        """Read every specification ID written in a file.

        Args:
            path (Path): The file, read as utf-8.

        Returns:
            SpecIdFile: The file's ID and its citations.

        Raises:
            OSError: When the file cannot be read.
            UnicodeDecodeError: When the file is not utf-8.
        """
        text = path.read_text(encoding="utf-8")
        citations: List[SpecIdCitation] = []
        for number, line in enumerate(text.splitlines(), start=1):
            for match in self.parser.SPEC_ID.finditer(line):
                spec_id = self.parser.normalise(match.group(0)) or match.group(0)
                page = self.index.resolve(spec_id)
                citations.append(
                    SpecIdCitation(
                        number,
                        match.start(),
                        match.group(0),
                        spec_id,
                        page.relative_to(self.index.root).as_posix() if page else None,
                    )
                )
        self.logger.info("Scanned %s: %d citations.", path, len(citations))
        return SpecIdFile(self._relative(path), self.parser.id_of(path), citations)
