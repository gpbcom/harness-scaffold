from __future__ import annotations

# Standard library imports
import json
from logging import Logger, getLogger
from pathlib import Path
from typing import List, Optional

# First-party imports
from bootstrap_harness.models.json_types import JsonTypes
from bootstrap_harness.team.integration.models.exceptions import SETeamIntegrationError


class IntegrationJson:
    """The JSON files of an integration and the typed reading of their values.

    Attributes:
        logger (Logger): Logger instance.
    """

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the reader.

        Args:
            logger (Optional[Logger]): Logger instance.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def text_of(self, value: JsonTypes.Value) -> str:
        """Return a value when it is a string.

        Args:
            value (JsonTypes.Value): The value.

        Returns:
            str: The value, or an empty string.
        """
        return value if isinstance(value, str) else ""

    def list_of(self, value: JsonTypes.Value) -> List[JsonTypes.Value]:
        """Return a value when it is a list.

        Args:
            value (JsonTypes.Value): The value.

        Returns:
            List[JsonTypes.Value]: The value, or an empty list.
        """
        return value if isinstance(value, list) else []

    def read(self, path: Path, what: str) -> JsonTypes.Object:
        """Read the JSON object stored at a path, refusing a missing or malformed file.

        Args:
            path (Path): The file.
            what (str): What the file is, for the message.

        Returns:
            JsonTypes.Object: The object.

        Raises:
            SETeamIntegrationError: When the file cannot be read or is not a JSON object.
        """
        try:
            loaded = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError) as error:
            self.logger.error("The %s %s cannot be read.", what, path)
            raise SETeamIntegrationError(f"The {what} {path} cannot be read: {type(error).__name__}.") from error
        if not isinstance(loaded, dict):
            self.logger.error("The %s %s is not a JSON object.", what, path)
            raise SETeamIntegrationError(f"The {what} {path} is not a JSON object.")
        found: JsonTypes.Object = loaded
        return found

    def write(self, path: Path, data: JsonTypes.Object) -> None:
        """Write data to a path as indented JSON.

        Args:
            path (Path): The file.
            data (JsonTypes.Object): The data.
        """
        self.logger.debug("Write data to a path as indented JSON.")
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
