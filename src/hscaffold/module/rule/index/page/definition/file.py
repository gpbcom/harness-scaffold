from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, NoReturn, Optional

# Third-party imports
import yaml
from pydantic import ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.core.file.text.exception import SETextFileUnreadable
from hscaffold.core.file.text.text import TextFile
from hscaffold.model.module.rule.definition.definition import RuleDefinition
from hscaffold.module.rule.exception import SERuleDefinitionUnreadableError


class RuleDefinitionFile:
    """The rule file of the new format, read beside the page of its rule.

    Attributes:
        SUFFIX (ClassVar[str]): The suffix of a rule file.
        text (TextFile): The reader of the files.
        logger (Logger): The logger of the class.

    Notes:
        - The class only reads: the writer of a rule file is the ``rule-add`` command's.
        - **The text of a file is never logged**, only its path.
    """

    SUFFIX: ClassVar[str] = ".yaml"

    def __init__(self, text: Optional[TextFile] = None, logger: Optional[Logger] = None) -> None:
        """Create the reader.

        Args:
            text (Optional[TextFile]): The reader of text files, a new one when ``None``.
            logger (Optional[Logger]): The logger to use, a module logger when ``None``.
        """
        self.text = text if text else TextFile()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _refuse(self, cause: str, path: Path, error: Optional[BaseException] = None) -> NoReturn:
        """Log an unusable rule file and raise its error.

        Args:
            cause (str): The sentence that says what is wrong.
            path (Path): The rule file, named in the log.
            error (Optional[BaseException]): The error that led to the refusal.

        Raises:
            SERuleDefinitionUnreadableError: Always.
        """
        self.logger.error("The rule file %s is unusable.", path)
        raise SERuleDefinitionUnreadableError(cause, "Fix the rule file.") from error

    ############################
    # Publicly Exposed Methods #
    ############################

    def definition_path(self, pages_dir: Path, rule_id: str) -> Path:
        """Give the path of the rule file of a rule.

        Args:
            pages_dir (Path): The folder of the rule pages.
            rule_id (str): The rule ID.

        Returns:
            Path: The rule file, beside the page of the rule.
        """
        return pages_dir / f"{rule_id}{self.SUFFIX}"

    def read(self, path: Path) -> Optional[RuleDefinition]:
        """Read a rule file into its definition.

        Args:
            path (Path): The rule file.

        Returns:
            Optional[RuleDefinition]: The definition, or ``None`` when the file does not exist.

        Raises:
            SERuleDefinitionUnreadableError: If the file is not UTF-8 or YAML, is not a mapping, is refused by the
                model, or holds an ID that is not its file name.
        """
        if not path.exists():
            self.logger.debug("No rule file at %s.", path)
            return None
        try:
            content = self.text.read(path)
        except SETextFileUnreadable as error:
            self._refuse(f"Cannot read the rule file {path}.", path, error)
        try:
            data = yaml.safe_load(content)
        except yaml.YAMLError as error:
            mark = getattr(error, "problem_mark", None)
            where = f" at line {mark.line + 1}" if mark is not None else ""
            self._refuse(f"Invalid YAML in {path}{where}.", path, error)
        if not isinstance(data, dict):
            self._refuse(f"The rule file {path} is not a mapping.", path)
        try:
            definition = RuleDefinition.model_validate(data)
        except (SEInvalidModelException, ValidationError) as error:
            self._refuse(f"The rule file {path} is invalid.", path, error)
        if definition.id != path.stem:
            self._refuse(f"The ID {definition.id!r} of {path} is not its file name.", path)
        self.logger.info("Read the rule file %s.", path)
        return definition
