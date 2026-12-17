from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import Generic, Optional, Type, TypeVar

# Third-party imports
import yaml
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.setup.interview.model import InterviewModel
from hscaffold.module.setup.interview.exception import (
    SEInterviewFileInvalid,
    SEInterviewFileMissing,
    SEInterviewFileUnparsable,
    SEInterviewFileUnreadable,
)

InterviewModelT = TypeVar("InterviewModelT", bound=InterviewModel)


class InterviewFile(Generic[InterviewModelT]):
    """Reads one YAML data file of the interview into its model.

    Attributes:
        model (Type[InterviewModelT]): The model the data of the file is validated against.
        logger (Logger): The logger of the file.

    Notes:
        - **No value of the file and no YAML text is ever logged**, only paths and type names.
    """

    def __init__(self, model: Type[InterviewModelT], logger: Optional[Logger] = None) -> None:
        """Create the reader of one kind of interview file.

        Args:
            model (Type[InterviewModelT]): The model the data of the file is validated against.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.model = model
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _read(self, path: Path) -> str:
        """Read the text of the file as UTF-8.

        Args:
            path (Path): The file to read.

        Returns:
            str: The text of the file.

        Raises:
            SEInterviewFileMissing: If the path does not exist.
            SEInterviewFileUnreadable: If the path is a folder, cannot be read or is not UTF-8.
        """
        self.logger.debug("Reading %s.", path)
        if not path.exists():
            self.logger.error("The file %s does not exist.", path)
            raise SEInterviewFileMissing(
                f"The file {path} does not exist.",
                "Create it, or restore it from the pack.",
            )
        try:
            return path.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError) as error:
            self.logger.error("Cannot read %s: %s.", path, type(error).__name__)
            raise SEInterviewFileUnreadable(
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
            SEInterviewFileUnparsable: If the text is not valid YAML.
        """
        self.logger.debug("Parsing %s.", path)
        try:
            data: JsonValue = yaml.safe_load(text)
        except yaml.YAMLError as error:
            self.logger.error("Cannot parse %s: %s.", path, type(error).__name__)
            mark = getattr(error, "problem_mark", None)
            where = f" at line {mark.line + 1}" if mark is not None else ""
            raise SEInterviewFileUnparsable(
                f"Cannot parse {path}{where}.",
                "Fix the YAML syntax of the file.",
            ) from error
        return data

    def _validate(self, path: Path, data: JsonValue) -> InterviewModelT:
        """Validate parsed data against the model.

        Args:
            path (Path): The file the data comes from, named in the refusal.
            data (JsonValue): The parsed content of the file.

        Returns:
            InterviewModelT: The validated model.

        Raises:
            SEInterviewFileInvalid: If the data does not validate, its cause naming the path and the reason.
        """
        self.logger.debug("Validating %s.", path)
        try:
            return self.model.model_validate(data)
        except SEInvalidModelException as error:
            self.logger.error("Refused %s: %s.", path, type(error).__name__)
            raise SEInterviewFileInvalid(f"{path}: {error.cause}", error.action) from error
        except ValidationError as error:
            first = error.errors()[0]
            location = ".".join(str(part) for part in first["loc"]) or "the file"
            self.logger.error("Invalid %s in %s.", location, path)
            raise SEInterviewFileInvalid(
                f"Invalid {location} in {path}.",
                "Check the file against the schema of its model.",
            ) from error

    ############################
    # Publicly Exposed Methods #
    ############################

    def read(self, path: Path) -> InterviewModelT:
        """Read, parse and validate one interview file.

        Args:
            path (Path): The file to read.

        Returns:
            InterviewModelT: The validated model.

        Raises:
            SEInterviewFileMissing: If the path does not exist.
            SEInterviewFileUnreadable: If the path is a folder, cannot be read or is not UTF-8.
            SEInterviewFileUnparsable: If the text is not valid YAML.
            SEInterviewFileInvalid: If the data does not validate.
        """
        model = self._validate(path, self._parse(path, self._read(path)))
        self.logger.info("Read %s.", path)
        return model
