from __future__ import annotations

# Standard library imports
import json
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Optional

# Third-party imports
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.engine.managed.exception import (
    SEManifestFileMissing,
    SEManifestFileUnparsable,
    SEManifestFileUnreadable,
    SEManifestFileUnwritable,
)
from hscaffold.model.engine.managed.file.exception import SEInvalidManagedFileException
from hscaffold.model.engine.managed.manifest.entry.enums import ManifestOwner
from hscaffold.model.engine.managed.manifest.exception import SEInvalidManifestException
from hscaffold.model.engine.managed.manifest.manifest import Manifest


class ManifestFile:
    """The file manifest.json of a scope: read, validated and written by this class only.

    Attributes:
        FOLDER_NAME (str): The folder of the file, below the root of its scope.
        FILE_NAME (str): The name of the file.
        logger (Logger): The logger of the file.

    Notes:
        - **No value of the file, no JSON text and no exception message is ever logged**, only paths and type names.
        - The text written is the same bytes on every system: UTF-8, no byte order mark, LF line ends, sorted keys.
    """

    FOLDER_NAME: ClassVar[str] = ".hscaffold"
    FILE_NAME: ClassVar[str] = "manifest.json"

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the file's reader and writer.

        Args:
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _read_text(self, path: Path) -> str:
        """Read the text of the file as UTF-8.

        Args:
            path (Path): The file to read.

        Returns:
            str: The text of the file.

        Raises:
            SEManifestFileMissing: If the path does not exist.
            SEManifestFileUnreadable: If the path is a folder, cannot be read or is not UTF-8.
        """
        self.logger.debug("Reading %s.", path)
        if not path.exists():
            self.logger.error("The file %s does not exist.", path)
            raise SEManifestFileMissing(
                f"The file {path} does not exist.",
                "Generate the files again, or pass the path of an existing manifest.json.",
            )
        try:
            return path.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError) as error:
            self.logger.error("Cannot read %s: %s.", path, type(error).__name__)
            raise SEManifestFileUnreadable(
                f"Cannot read {path}.",
                "Check that it is a file in UTF-8 that you may read.",
            ) from error

    def _parse_json(self, path: Path, text: str) -> JsonValue:
        """Parse JSON text.

        Args:
            path (Path): The file the text comes from, named in the refusal.
            text (str): The JSON text.

        Returns:
            JsonValue: The parsed data.

        Raises:
            SEManifestFileUnparsable: If the text is not valid JSON.
        """
        self.logger.debug("Parsing %s.", path)
        try:
            data: JsonValue = json.loads(text)
        except json.JSONDecodeError as error:
            self.logger.error("Cannot parse %s: %s.", path, type(error).__name__)
            raise SEManifestFileUnparsable(
                f"Cannot parse {path} at line {error.lineno}, column {error.colno}.",
                "Fix the JSON syntax of the file, or generate it again.",
            ) from error
        return data

    ############################
    # Publicly Exposed Methods #
    ############################

    def location(self, scope_root: Path) -> Path:
        """Give the place of the manifest of a scope.

        Args:
            scope_root (Path): The project folder at project scope, the user's home at global scope.

        Returns:
            Path: The path of manifest.json below the root.
        """
        return scope_root / self.FOLDER_NAME / self.FILE_NAME

    def read(self, scope_root: Path) -> Optional[Manifest]:
        """Read the manifest of a scope, if there is one.

        Args:
            scope_root (Path): The root of the scope.

        Returns:
            Optional[Manifest]: The manifest, or ``None`` when its file does not exist.
        """
        path = self.location(scope_root)
        if not path.exists():
            self.logger.debug("No manifest at %s.", path)
            return None
        return self.parse(path)

    def parse(self, path: Path) -> Manifest:
        """Read, parse and validate a manifest.json file.

        Args:
            path (Path): The file to parse.

        Returns:
            Manifest: The validated manifest.

        Raises:
            SEInvalidManifestException: If the data is invalid, its cause naming the path.
            SEInvalidManagedFileException: If an entry is invalid, its cause naming the path.
        """
        self.logger.debug("Parsing the manifest %s.", path)
        data = self._parse_json(path, self._read_text(path))
        try:
            manifest = self.to_model(data)
        except (SEInvalidManifestException, SEInvalidManagedFileException) as error:
            self.logger.error("Refused %s: %s.", path, type(error).__name__)
            raise type(error)(f"{path}: {error.cause}", error.action) from error
        self.logger.info("Parsed %s.", path)
        return manifest

    def to_model(self, data: JsonValue) -> Manifest:
        """Validate parsed data as a manifest.

        Args:
            data (JsonValue): The parsed content of a manifest.json.

        Returns:
            Manifest: The validated manifest.

        Raises:
            SEInvalidManifestException: If a validation error escapes the models' own exceptions.
        """
        self.logger.debug("Validating the manifest.")
        try:
            return Manifest.model_validate(data)
        except ValidationError as error:
            first = error.errors()[0]
            location = ".".join(str(part) for part in first["loc"]) or self.FILE_NAME
            self.logger.error("Invalid manifest at %s.", location)
            raise SEInvalidManifestException(
                f"Invalid {location}.",
                "Check the field against the manifest schema.",
            ) from error

    def to_json(self, manifest: Manifest) -> str:
        """Render a manifest as JSON text.

        Args:
            manifest (Manifest): The manifest to render.

        Returns:
            str: The JSON text, keys sorted and entries sorted by path, ending with one line end.

        Notes:
            - An entry the engine owns is written without its ``owner``, the value a missing key reads as, so that a
              manifest with no team-owned entry keeps its bytes.
        """
        self.logger.debug("Rendering the manifest as JSON.")
        data = manifest.model_dump(mode="json", by_alias=True, exclude_none=True)
        data["files"] = sorted(data["files"], key=lambda entry: entry["path"])
        for entry in data["files"]:
            if entry["owner"] == ManifestOwner.ENGINE.value:
                del entry["owner"]
        return json.dumps(data, sort_keys=True, indent=2, ensure_ascii=False) + "\n"

    def save(self, manifest: Manifest, path: Path) -> bool:
        """Write a manifest, unless the file already holds the same bytes.

        Args:
            manifest (Manifest): The manifest to write.
            path (Path): The file to write.

        Returns:
            bool: ``True`` when the file was written, ``False`` when it was unchanged.

        Raises:
            SEManifestFileUnwritable: If the folder or the file cannot be written.
        """
        data = self.to_json(manifest).encode("utf-8")
        try:
            if path.is_file() and path.read_bytes() == data:
                self.logger.info("Left %s unchanged.", path)
                return False
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)
        except OSError as error:
            self.logger.error("Cannot write %s: %s.", path, type(error).__name__)
            raise SEManifestFileUnwritable(
                f"Cannot write {path}.",
                "Check that the folder can be created and that you may write to it.",
            ) from error
        self.logger.info("Wrote %s.", path)
        return True
