from __future__ import annotations

# Standard library imports
import json
import os
import tempfile
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Optional

# Third-party imports
from pydantic import ValidationError

# First-party imports
from hscaffold.core.exception.base_exceptions import SEInvalidModelException
from hscaffold.model.module.spec.screenshot.manifest.manifest import ScreenshotManifest
from hscaffold.module.spec.screenshot.exception import SESpecScreenshotManifestUnreadable, SESpecScreenshotUnwritable


class ScreenshotManifestFile:
    """The ``gui-manifest.json`` file: the one class that reads and writes it.

    Attributes:
        NAME (ClassVar[str]): The name of the file.
        logger (Logger): The logger of the class.
    """

    NAME: ClassVar[str] = "gui-manifest.json"

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the handler of the manifest file.

        Args:
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def path(self, folder: Path) -> Path:
        """Give the manifest file of a folder.

        Args:
            folder (Path): The screenshots folder.

        Returns:
            Path: The manifest file in it.
        """
        return folder / self.NAME

    def read(self, path: Path) -> ScreenshotManifest:
        """Read the manifest.

        Args:
            path (Path): The manifest file.

        Returns:
            ScreenshotManifest: The manifest, an empty one when the file is missing.

        Raises:
            SESpecScreenshotManifestUnreadable: When the file is unreadable or invalid.
        """
        if not path.is_file():
            self.logger.debug("The manifest %s is missing, so it is empty.", path)
            return ScreenshotManifest()
        try:
            manifest = ScreenshotManifest.model_validate(json.loads(path.read_text(encoding="utf-8")))
        except (OSError, SEInvalidModelException, ValidationError, ValueError) as error:
            self.logger.error("The manifest %s cannot be read: %s", path, type(error).__name__)
            raise SESpecScreenshotManifestUnreadable(
                f"{path} cannot be read as a screenshot manifest.",
                "Fix the file, or delete it so that the next run draws it again.",
            ) from error
        self.logger.debug("Read %d entries from %s.", len(manifest.entries), path)
        return manifest

    def render(self, manifest: ScreenshotManifest) -> str:
        """Render the manifest as text.

        Args:
            manifest (ScreenshotManifest): The manifest.

        Returns:
            str: Sorted, indented JSON ending in a line feed, with no date and no host.
        """
        self.logger.debug("Rendering %d entries.", len(manifest.entries))
        data = manifest.model_dump(mode="json", by_alias=True)
        data["entries"] = sorted(data["entries"], key=lambda entry: entry["path"])
        return json.dumps(data, sort_keys=True, indent=2, ensure_ascii=True) + "\n"

    def write(self, path: Path, manifest: ScreenshotManifest) -> bool:
        """Write the manifest whole or not at all.

        Args:
            path (Path): The manifest file.
            manifest (ScreenshotManifest): The manifest.

        Returns:
            bool: True when the file was written, False when it already held this text.

        Raises:
            SESpecScreenshotUnwritable: When the file cannot be written, the old file unchanged.
        """
        data = self.render(manifest).encode("utf-8")
        temporary: Optional[str] = None
        try:
            if path.is_file() and path.read_bytes() == data:
                self.logger.debug("The manifest %s is unchanged.", path)
                return False
            path.parent.mkdir(parents=True, exist_ok=True)
            handle, temporary = tempfile.mkstemp(dir=path.parent, prefix=".", suffix=".tmp")
            with os.fdopen(handle, "wb") as stream:
                stream.write(data)
            os.replace(temporary, path)
        except OSError as error:
            if temporary is not None:
                Path(temporary).unlink(missing_ok=True)
            self.logger.error("The manifest %s cannot be written: %s", path, type(error).__name__)
            raise SESpecScreenshotUnwritable(
                f"{path} cannot be written.",
                "Check that the folder exists and is writable.",
            ) from error
        self.logger.info("Wrote the manifest %s.", path)
        return True
