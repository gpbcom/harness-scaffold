from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import Optional

# Third-party imports
import yaml
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.config.exceptions import (
    SEHarnessFileMissing,
    SEHarnessFileUnparsable,
    SEHarnessFileUnreadable,
)
from hscaffold.models.config.harness_config.exceptions import SEInvalidHarnessConfigException
from hscaffold.models.config.harness_config.harness_config import HarnessConfig


class HarnessConfigLoader:
    """Read, parse and validate a harness.yaml file, and never write it.

    Attributes:
        logger (Logger): The logger of the loader.

    Notes:
        - **No value of the file, no YAML text and no exception message is ever logged**, only paths and type names.
        - The writer of the file is ``HarnessConfigWriter``.
    """

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the loader.

        Args:
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _read(self, path: Path) -> str:
        """Read the text of the file as UTF-8, any line end accepted.

        Args:
            path (Path): The file to read.

        Returns:
            str: The text of the file.

        Raises:
            SEHarnessFileMissing: If the path does not exist.
            SEHarnessFileUnreadable: If the path is a folder, cannot be read or is not UTF-8.
        """
        self.logger.debug("Reading %s.", path)
        if not path.exists():
            self.logger.error("The file %s does not exist.", path)
            raise SEHarnessFileMissing(
                f"The file {path} does not exist.",
                "Create it, or pass the path of an existing harness.yaml.",
            )
        try:
            return path.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError) as error:
            self.logger.error("Cannot read %s: %s.", path, type(error).__name__)
            raise SEHarnessFileUnreadable(
                f"Cannot read {path}.",
                "Check that it is a file in UTF-8 that you may read.",
            ) from error

    def _parse(self, path: Path, text: str) -> JsonValue:
        """Parse YAML text.

        Args:
            path (Path): The file the text comes from, named in the refusal.
            text (str): The YAML text.

        Returns:
            JsonValue: The parsed data.

        Raises:
            SEHarnessFileUnparsable: If the text is not valid YAML.
        """
        self.logger.debug("Parsing %s.", path)
        try:
            data: JsonValue = yaml.safe_load(text)
        except yaml.YAMLError as error:
            self.logger.error("Cannot parse %s: %s.", path, type(error).__name__)
            mark = getattr(error, "problem_mark", None)
            where = f" at line {mark.line + 1}, column {mark.column + 1}" if mark is not None else ""
            raise SEHarnessFileUnparsable(
                f"Cannot parse {path}{where}.",
                "Fix the YAML syntax of the file.",
            ) from error
        return data

    ############################
    # Publicly Exposed Methods #
    ############################

    def load(self, path: Path) -> HarnessConfig:
        """Load and validate a harness.yaml file.

        Args:
            path (Path): The file to load.

        Returns:
            HarnessConfig: The validated configuration.

        Raises:
            SEHarnessFileMissing: If the path does not exist.
            SEHarnessFileUnreadable: If the path cannot be read as UTF-8 text.
            SEHarnessFileUnparsable: If the text is not valid YAML.
            SEInvalidHarnessConfigException: If the data is invalid, its cause naming the path.
        """
        self.logger.debug("Loading %s.", path)
        data = self._parse(path, self._read(path))
        try:
            config = self.validate(data)
        except SEInvalidHarnessConfigException as error:
            self.logger.error("Refused %s: %s.", path, type(error).__name__)
            raise type(error)(f"{path}: {error.cause}", error.action) from error
        self.logger.info("Loaded %s.", path)
        return config

    def validate(self, data: JsonValue) -> HarnessConfig:
        """Validate parsed data as a harness configuration.

        Args:
            data (JsonValue): The parsed content of a harness.yaml.

        Returns:
            HarnessConfig: The validated configuration.

        Raises:
            SEInvalidHarnessConfigException: If a validation error escapes the models' own exceptions.
        """
        self.logger.debug("Validating the harness configuration.")
        try:
            return HarnessConfig.model_validate(data)
        except ValidationError as error:
            first = error.errors()[0]
            location = ".".join(str(part) for part in first["loc"]) or "harness.yaml"
            self.logger.error("Invalid harness configuration at %s.", location)
            raise SEInvalidHarnessConfigException(
                f"Invalid {location}.",
                "Check the field against the harness.yaml schema.",
            ) from error
