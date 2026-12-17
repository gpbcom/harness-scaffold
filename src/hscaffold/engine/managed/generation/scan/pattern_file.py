from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional, Set

# Third-party imports
import yaml
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.file.text.exception import SETextFileUnreadable
from hscaffold.core.file.text.text import TextFile
from hscaffold.engine.managed.generation.scan.exception import SEScanPatternFileUnparsable, SEScanPatternFileUnreadable
from hscaffold.model.engine.managed.safety.scan.pattern.exception import SEInvalidSafetyScanPatternException
from hscaffold.model.engine.managed.safety.scan.pattern.pattern import SafetyScanPattern


class ScanPatternFile:
    """The catalogue of the patterns the safety scan looks for: read from its YAML file.

    Attributes:
        FILE_NAME (ClassVar[str]): The name of the packaged catalogue, beside this module.
        KEY (ClassVar[str]): The only top-level key of the file.
        logger (Logger): The logger of the file.

    Notes:
        - The patterns are data, so they live in the YAML file and not in code.
    """

    FILE_NAME: ClassVar[str] = "scan-patterns.yaml"
    KEY: ClassVar[str] = "patterns"

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the reader.

        Args:
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _unparsable(self, path: Path, problem: str) -> SEScanPatternFileUnparsable:
        """Build the error of a file that is no catalogue.

        Args:
            path (Path): The file read.
            problem (str): What is wrong with it, as a sentence.

        Returns:
            SEScanPatternFileUnparsable: The error to raise.
        """
        return SEScanPatternFileUnparsable(
            f"The scan patterns of {path} are unparsable: {problem}",
            "Write a patterns list of name, kind, pattern and what, with each name once.",
        )

    def _items(self, path: Path, text: str) -> List[JsonValue]:
        """Parse the text and return the list of items under ``patterns``.

        Args:
            path (Path): The file read.
            text (str): Its text.

        Returns:
            List[JsonValue]: The items, each a mapping.

        Raises:
            SEScanPatternFileUnparsable: If the text is not YAML or not a catalogue.
        """
        try:
            data = yaml.safe_load(text)
        except yaml.YAMLError as error:
            self.logger.error("Cannot parse %s: %s.", path, type(error).__name__)
            raise SEScanPatternFileUnparsable(
                f"The scan patterns of {path} are no YAML.",
                "Fix the file, then run the command again.",
            ) from error
        if not isinstance(data, dict) or set(data) != {self.KEY}:
            self.logger.error("The top level of %s is no mapping of the one key.", path)
            raise self._unparsable(path, f"the top level must be a mapping of the one key {self.KEY}.")
        items = data[self.KEY]
        if not isinstance(items, list) or not all(isinstance(item, dict) for item in items):
            self.logger.error("The patterns of %s are no list of mappings.", path)
            raise self._unparsable(path, f"{self.KEY} must be a list of mappings.")
        return items

    def _build(self, path: Path, item: JsonValue) -> SafetyScanPattern:
        """Build one pattern from its mapping.

        Args:
            path (Path): The file read.
            item (JsonValue): The mapping of the pattern.

        Returns:
            SafetyScanPattern: The pattern.

        Raises:
            SEScanPatternFileUnparsable: If the model refuses the item.
        """
        try:
            return SafetyScanPattern.model_validate(item)
        except (SEInvalidSafetyScanPatternException, ValidationError) as error:
            self.logger.error("A pattern of %s is refused: %s.", path, type(error).__name__)
            raise SEScanPatternFileUnparsable(
                f"A pattern of {path} is refused: {error}",
                "Fix the pattern, then run the command again.",
            ) from error

    ############################
    # Publicly Exposed Methods #
    ############################

    def location(self) -> Path:
        """Give the place of the packaged catalogue.

        Returns:
            Path: The packaged catalogue, beside this module.
        """
        return Path(__file__).parent / self.FILE_NAME

    def read(self, path: Optional[Path] = None) -> List[SafetyScanPattern]:
        """Read the patterns of a catalogue.

        Args:
            path (Optional[Path]): The file to read, or ``None`` for the packaged catalogue.

        Returns:
            List[SafetyScanPattern]: The patterns, in the order of the file.

        Raises:
            SEScanPatternFileUnreadable: If the file is missing, is a folder, cannot be read or is not UTF-8.
            SEScanPatternFileUnparsable: If the file is no catalogue, a pattern is refused or a name is listed twice.
        """
        path = path if path else self.location()
        self.logger.debug("Reading the scan patterns of %s.", path)
        try:
            text = TextFile().read(path)
        except SETextFileUnreadable as error:
            self.logger.error("Cannot read %s.", path)
            raise SEScanPatternFileUnreadable(
                f"Cannot read the scan patterns of {path}.",
                "Check that it is a file in UTF-8 that you may read.",
            ) from error
        patterns = [self._build(path, item) for item in self._items(path, text)]
        names: Set[str] = set()
        for pattern in patterns:
            if pattern.name in names:
                self.logger.error("The name %s is listed twice in %s.", pattern.name, path)
                raise self._unparsable(path, f"the name {pattern.name} is listed twice.")
            names.add(pattern.name)
        self.logger.info("Read %d scan patterns from %s.", len(patterns), path)
        return patterns
