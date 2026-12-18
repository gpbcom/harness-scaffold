from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, NoReturn, Optional, Tuple

# Third-party imports
import yaml
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.core.file.text.exception import SETextFileUnreadable
from hscaffold.core.file.text.text import TextFile
from hscaffold.model.module.rule.draft.draft import RuleDraft
from hscaffold.module.rule.draft.exception import SERuleDraftUnreadableError


class RuleDraftFile:
    """The reader of the YAML draft of a rule.

    Attributes:
        REQUIRED (ClassVar[Tuple[str, ...]]): The keys a draft must hold.
        text (TextFile): The reader of the files.
        logger (Logger): The logger of the class.

    Notes:
        - **No text of a draft is logged**, only its path.
    """

    REQUIRED: ClassVar[Tuple[str, ...]] = ("title", "statement", "why", "check", "enforcers", "broken", "clean")

    def __init__(self, text: Optional[TextFile] = None, logger: Optional[Logger] = None) -> None:
        """Create the draft file reader.

        Args:
            text (Optional[TextFile]): The reader to use, a new one when ``None``.
            logger (Optional[Logger]): The logger to use, a module logger when ``None``.
        """
        self.text = text if text else TextFile()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _reason(self, error: BaseException, data: Dict[str, JsonValue]) -> str:
        """Give the reason a model refused a draft.

        Args:
            error (BaseException): The error the model raised.
            data (Dict[str, JsonValue]): The mapping read from the file.

        Returns:
            str: The field and the message of each problem, or the message of the error, then the missing keys.
        """
        missing = [key for key in self.REQUIRED if key not in data]
        self.logger.debug("The draft lacks %d required keys.", len(missing))
        absent = f" Missing keys: {', '.join(missing)}." if missing else ""
        if isinstance(error, ValidationError):
            parts: List[str] = []
            for problem in error.errors():
                field = ".".join(str(item) for item in problem["loc"])
                parts.append(f"{field}: {problem['msg']}" if field else str(problem["msg"]))
            return " ".join(parts) + absent
        return str(error) + absent

    def _refuse(self, cause: str, path: Path, error: Optional[BaseException] = None) -> NoReturn:
        """Log an unusable draft and raise its error.

        Args:
            cause (str): The sentence that says what is wrong.
            path (Path): The draft file, named in the log.
            error (Optional[BaseException]): The error that led to the refusal.

        Raises:
            SERuleDraftUnreadableError: Always.
        """
        self.logger.error("The draft %s is unusable.", path)
        raise SERuleDraftUnreadableError(cause, "Fix the draft file.") from error

    ############################
    # Publicly Exposed Methods #
    ############################

    def read(self, path: Path) -> RuleDraft:
        """Read the YAML draft of a rule.

        Args:
            path (Path): The draft file.

        Returns:
            RuleDraft: The draft.

        Raises:
            SERuleDraftUnreadableError: If the file is missing, is a folder or is not UTF-8 or YAML, is not a
                mapping, or is refused by the model.
        """
        if not path.is_file():
            self._refuse(f"The draft {path} is not a file.", path)
        try:
            content = self.text.read(path)
        except SETextFileUnreadable as error:
            self._refuse(f"Cannot read the draft {path}.", path, error)
        try:
            data = yaml.safe_load(content)
        except yaml.YAMLError as error:
            mark = getattr(error, "problem_mark", None)
            where = f" at line {mark.line + 1}" if mark is not None else ""
            self._refuse(f"Invalid YAML in {path}{where}.", path, error)
        if not isinstance(data, dict):
            self._refuse(f"The draft {path} is not a mapping.", path)
        try:
            draft = RuleDraft.model_validate(data)
        except (SEInvalidModelException, ValidationError) as error:
            self._refuse(f"The draft {path} is invalid. {self._reason(error, data)}", path, error)
        self.logger.info("Read the draft %s.", path)
        return draft
