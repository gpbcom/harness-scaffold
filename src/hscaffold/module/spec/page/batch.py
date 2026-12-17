from __future__ import annotations

# Standard library imports
import json
from logging import Logger, getLogger
from pathlib import Path
from typing import List, Optional

# Third-party imports
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.model.module.spec.page.exception import SEInvalidSpecPageRequestException
from hscaffold.model.module.spec.page.request import SpecPageRequest
from hscaffold.module.spec.exception import SESpecPageRequestInvalid


class PageBatchFile:
    """The batch file of ``--batch``, a JSON list with one object per page.

    Attributes:
        logger (Logger): The logger of the class.
    """

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the reader of a batch file.

        Args:
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _items(self, path: Path) -> List[JsonValue]:
        """Read the raw objects of a batch file.

        Args:
            path (Path): The batch file.

        Returns:
            List[JsonValue]: The non-empty list the file holds.

        Raises:
            SESpecPageRequestInvalid: If the file is missing, unreadable, not UTF-8, not JSON or not a non-empty list.
        """
        try:
            text = path.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError) as error:
            self.logger.error("The batch file %s cannot be read: %s", path, type(error).__name__)
            raise SESpecPageRequestInvalid(
                f"The batch file {path} cannot be read.",
                "Give a readable UTF-8 file.",
            ) from error
        try:
            data: JsonValue = json.loads(text)
        except ValueError as error:
            self.logger.error("The batch file %s is not JSON: %s", path, type(error).__name__)
            raise SESpecPageRequestInvalid(
                f"The batch file {path} is not valid JSON.",
                "Fix the JSON syntax of the file.",
            ) from error
        if not isinstance(data, list) or not data:
            self.logger.error("The batch file %s is not a non-empty list.", path)
            raise SESpecPageRequestInvalid(
                f"The batch file {path} is not a non-empty list.",
                "Write the file as a JSON list with one object per page.",
            )
        return data

    ############################
    # Publicly Exposed Methods #
    ############################

    def read(self, path: Path) -> List[SpecPageRequest]:
        """Read the page requests of a batch file.

        Args:
            path (Path): The batch file.

        Returns:
            List[SpecPageRequest]: The requests, in file order.

        Raises:
            SESpecPageRequestInvalid: If the file is invalid or an object is refused.
        """
        requests: List[SpecPageRequest] = []
        for index, item in enumerate(self._items(path)):
            try:
                requests.append(SpecPageRequest.model_validate(item))
            except (SEInvalidSpecPageRequestException, ValidationError, ValueError) as error:
                self.logger.error("Object %d of %s is refused: %s", index, path, type(error).__name__)
                raise SESpecPageRequestInvalid(
                    f"Object {index} of the batch file {path} is refused: {error}",
                    "Fix the object.",
                ) from error
        self.logger.info("Read %d page requests from %s.", len(requests), path)
        return requests
