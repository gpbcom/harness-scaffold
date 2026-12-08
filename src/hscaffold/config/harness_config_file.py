from __future__ import annotations

# Standard library imports
import os
from logging import Logger, getLogger
from pathlib import Path
from tempfile import mkstemp
from typing import Optional

# Third-party imports
import yaml
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.config.exceptions import (
    SEHarnessFileMissing,
    SEHarnessFileUnparsable,
    SEHarnessFileUnreadable,
    SEHarnessFileUnwritable,
)
from hscaffold.models.config.harness_config.exceptions import (
    SEHarnessConfigCredential,
    SEInvalidHarnessConfigException,
)
from hscaffold.models.config.harness_config.harness_config import HarnessConfig
from hscaffold.models.config.harness_section import HarnessSection


class HarnessConfigFile:
    """The harness.yaml file: read, parsed and validated, or written, by this class only.

    Attributes:
        logger (Logger): The logger of the file.

    Notes:
        - **No value of the file, no YAML text and no exception message is ever logged**, only paths and type names.
        - **A credential is refused before anything is written**, and its value is never logged.
        - The text written is the same bytes on every system: UTF-8, LF line ends, keys in the model's order.
    """

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the file's reader and writer.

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

    def _find_credential(self, value: JsonValue, prefix: str) -> Optional[str]:
        """Find the first mapping key that names a credential.

        Args:
            value (JsonValue): A mapping, a list or a scalar of the dumped model.
            prefix (str): The dotted path of the value, empty at the root.

        Returns:
            Optional[str]: The dotted path of the first credential key, or ``None``.
        """
        self.logger.debug("Looking for a credential key under %r.", prefix)
        if isinstance(value, dict):
            for key, item in value.items():
                path = f"{prefix}.{key}" if prefix else str(key)
                if HarnessSection.is_credential(str(key)):
                    return path
                found = self._find_credential(item, path)
                if found:
                    return found
        elif isinstance(value, list):
            for index, item in enumerate(value):
                found = self._find_credential(item, f"{prefix}[{index}]")
                if found:
                    return found
        return None

    def _replace(self, text: str, path: Path) -> None:
        """Write text to a temporary file beside the target, then move it onto the target.

        Args:
            text (str): The YAML text to write.
            path (Path): The file to replace.

        Raises:
            SEHarnessFileUnwritable: If the temporary file cannot be written or moved.

        Notes:
            - The temporary file is removed on any failure, and an existing target is left as it was.
            - Neither the text nor a value is logged.
        """
        temporary: Optional[Path] = None
        try:
            descriptor, name = mkstemp(dir=path.parent, prefix=f".{path.name}.", suffix=".tmp")
            temporary = Path(name)
            self.logger.debug("Writing %s through the temporary file %s.", path, temporary.name)
            with os.fdopen(descriptor, "w", encoding="utf-8", newline="\n") as handle:
                handle.write(text)
            os.replace(temporary, path)
        except OSError as error:
            if temporary is not None:
                temporary.unlink(missing_ok=True)
            reason = error.strerror or type(error).__name__
            self.logger.error("Cannot write %s: %s.", path, type(error).__name__)
            raise SEHarnessFileUnwritable(
                f"Cannot write {path}: {reason}.",
                "Check that the folder exists and that you may write to it.",
            ) from error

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

    def read_data(self, path: Path) -> JsonValue:
        """Read and parse a harness.yaml file without validating it.

        Args:
            path (Path): The file to read.

        Returns:
            JsonValue: The parsed YAML, a dict for a mapping file and ``None`` for an empty file.

        Raises:
            SEHarnessFileMissing: If the path does not exist.
            SEHarnessFileUnreadable: If the path is a folder, cannot be read or is not UTF-8.
            SEHarnessFileUnparsable: If the text is not valid YAML.

        Notes:
            - The file is never changed, and no value of it is logged.
        """
        self.logger.debug("Reading the data of %s.", path)
        return self._parse(path, self._read(path))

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

    def dump(self, config: HarnessSection) -> str:
        """Render a model as YAML text.

        Args:
            config (HarnessSection): The model to render.

        Returns:
            str: The YAML text, keys in the model's order, ending with one line end.

        Raises:
            SEHarnessConfigCredential: If a key of the model names a credential.
        """
        self.logger.debug("Dumping %s to YAML.", type(config).__name__)
        data = config.model_dump(mode="json", exclude_none=True)
        path = self._find_credential(data, "")
        if path:
            self.logger.error("Refused to write the credential key %s of %s.", path, type(config).__name__)
            raise SEHarnessConfigCredential(
                f"Invalid {path}: harness.yaml never holds a credential.",
                "Keep the credential in the keyring and name its entry in a key ending '-key'.",
            )
        return yaml.safe_dump(data, allow_unicode=True, default_flow_style=False, sort_keys=False, width=4096)

    def write(self, config: HarnessSection, path: Path) -> None:
        """Write a model to harness.yaml.

        Args:
            config (HarnessSection): The model to write.
            path (Path): The file to write.

        Raises:
            SEHarnessConfigCredential: If a key of the model names a credential, and then nothing is written.
            SEHarnessFileUnwritable: If the file cannot be written.
        """
        text = self.dump(config)
        self._replace(text, path)
        self.logger.info("Wrote %s.", path)
