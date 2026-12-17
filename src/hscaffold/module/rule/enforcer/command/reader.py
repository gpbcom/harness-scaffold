from __future__ import annotations

# Standard library imports
import json
import re
from logging import Logger, getLogger
from typing import Dict, List, Optional
from urllib.parse import unquote, urlparse

# Third-party imports
from pydantic import JsonValue

# First-party imports
from hscaffold.model.module.rule.enforcer.command.command import EnforcerCommand
from hscaffold.model.module.rule.enforcer.command.enums import OutputFormat
from hscaffold.module.rule.exception import SERuleEnforcerRunError


class CommandOutputReader:
    """Reads the files a tool's output names.

    Attributes:
        logger (Logger): Logger instance.
    """

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the reader.

        Args:
            logger (Optional[Logger]): Logger to use. A logger named after the module is created when omitted.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _parse(self, output: str) -> JsonValue:
        """Parse the output as JSON.

        Args:
            output (str): The standard output of the tool.

        Returns:
            JsonValue: The parsed document.

        Raises:
            SERuleEnforcerRunError: When the output is not valid JSON.
        """
        try:
            return json.loads(output)
        except ValueError as error:
            self.logger.error("The output of the enforcer command is not JSON.")
            raise SERuleEnforcerRunError(
                "The output of the enforcer command is not valid JSON.",
                "Check the output format of the command, or run the tool by hand.",
            ) from error

    def _path(self, uri: str) -> str:
        """Turn a SARIF URI into the path a tool wrote.

        Args:
            uri (str): The URI of an artifact.

        Returns:
            str: The path of a ``file:`` URI, any other URI unchanged.
        """
        self.logger.debug("Reading an artifact URI.")
        parsed = urlparse(uri)
        if parsed.scheme != "file":
            return uri
        path = unquote(parsed.path)
        if re.match(r"^/[A-Za-z]:", path):
            return path[1:]
        return path

    def _sarif(self, document: JsonValue) -> List[str]:
        """Read the artifact URIs of a SARIF document.

        Args:
            document (JsonValue): The parsed SARIF document.

        Returns:
            List[str]: The paths, with duplicates.

        Raises:
            SERuleEnforcerRunError: When the document is not an object.
        """
        if not isinstance(document, dict):
            self.logger.error("The SARIF output is not an object.")
            raise SERuleEnforcerRunError(
                "The SARIF output is not a JSON object.",
                "Check that the command writes a SARIF document.",
            )
        found: List[str] = []
        for run in self._items(document.get("runs")):
            for result in self._items(self._member(run, "results")):
                for location in self._items(self._member(result, "locations")):
                    physical = self._member(location, "physicalLocation")
                    artifact = self._member(physical, "artifactLocation")
                    uri = self._member(artifact, "uri")
                    if isinstance(uri, str):
                        found.append(self._path(uri))
        return found

    def _member(self, value: JsonValue, key: str) -> JsonValue:
        """Read one key of an object.

        Args:
            value (JsonValue): A parsed value.
            key (str): The key to read.

        Returns:
            JsonValue: The member, or ``None`` when the value is no object or has no such key.
        """
        return value.get(key) if isinstance(value, dict) else None

    def _items(self, value: JsonValue) -> List[JsonValue]:
        """Read an array.

        Args:
            value (JsonValue): A parsed value.

        Returns:
            List[JsonValue]: The items, empty when the value is no array.
        """
        return list(value) if isinstance(value, list) else []

    def _keyed(self, value: JsonValue, key: str) -> List[str]:
        """Collect the string values of a key at any depth.

        Args:
            value (JsonValue): A parsed value.
            key (str): The key that names a file.

        Returns:
            List[str]: The values, with duplicates.
        """
        self.logger.debug("Collecting the values of the key %s.", key)
        found: List[str] = []
        if isinstance(value, dict):
            members: Dict[str, JsonValue] = value
            for name, member in members.items():
                if name == key and isinstance(member, str):
                    found.append(member)
                else:
                    found.extend(self._keyed(member, key))
        elif isinstance(value, list):
            for item in value:
                found.extend(self._keyed(item, key))
        return found

    def _lines(self, output: str, pattern: str) -> List[str]:
        """Collect the ``file`` group of each matching line.

        Args:
            output (str): The standard output of the tool.
            pattern (str): The regular expression with a ``file`` group.

        Returns:
            List[str]: The files, with duplicates.
        """
        self.logger.debug("Matching the lines of the output.")
        found: List[str] = []
        for line in output.splitlines():
            match = re.search(pattern, line)
            if match is not None:
                found.append(match.group(EnforcerCommand.FILE_GROUP))
        return found

    ############################
    # Publicly Exposed Methods #
    ############################

    def files(self, output: str, command: EnforcerCommand) -> List[str]:
        """Read the files the output of a tool names.

        Args:
            output (str): The standard output of the tool.
            command (EnforcerCommand): The enforcer's command, which says how to read the output.

        Returns:
            List[str]: The files as the tool wrote them, in first-seen order and without duplicates.

        Raises:
            SERuleEnforcerRunError: When a SARIF or JSON output is not valid, or a SARIF document is no object.
        """
        found: List[str] = []
        match command.output:
            case OutputFormat.SARIF:
                found = self._sarif(self._parse(output))
            case OutputFormat.JSON:
                found = self._keyed(self._parse(output), command.file_key if command.file_key else "")
            case OutputFormat.LINE:
                found = self._lines(output, command.file_pattern if command.file_pattern else "")
            case OutputFormat.EXIT_CODE:
                found = []
        files = list(dict.fromkeys(found))
        self.logger.debug("The output of the enforcer command names %d files.", len(files))
        return files
