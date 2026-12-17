from __future__ import annotations

# Standard library imports
import os
import uuid
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Optional

# Third-party imports
import yaml
from pydantic import ValidationError

# First-party imports
from hscaffold.extension.registry.source.exception import SEPackSourceLockError, SEPackSourceWriteError
from hscaffold.model.extension.registry.source.lock.exception import SEInvalidPackLockException
from hscaffold.model.extension.registry.source.lock.lock import PackLock
from hscaffold.model.extension.registry.source.pin.exception import SEInvalidPackPinException


class PackLockFile:
    """The lock file ``hscaffold.lock`` at the project root, read and written by this class only.

    Attributes:
        FILE_NAME (ClassVar[str]): The name of the lock file.
        logger (Logger): The logger of the class.

    Notes:
        - The text written is the same bytes on every system: UTF-8, LF line ends, sorted keys.
        - **No value of the file is ever logged**, only paths and type names.
    """

    FILE_NAME: ClassVar[str] = "hscaffold.lock"

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the reader and writer.

        Args:
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def location(self, root: Path) -> Path:
        """Give the place of the lock file.

        Args:
            root (Path): The project root.

        Returns:
            Path: The path of ``hscaffold.lock``.
        """
        return root / self.FILE_NAME

    def read(self, root: Path) -> PackLock:
        """Read the lock of a project.

        Args:
            root (Path): The project root.

        Returns:
            PackLock: The lock, empty when the file does not exist.

        Raises:
            SEPackSourceLockError: If the file cannot be read, is not YAML, is not a mapping or is invalid.
        """
        path = self.location(root)
        if not path.exists():
            self.logger.debug("No lock at %s.", path)
            return PackLock()
        try:
            data = yaml.safe_load(path.read_text(encoding="utf-8"))
        except (OSError, UnicodeDecodeError, yaml.YAMLError) as error:
            self.logger.error("Cannot read %s: %s.", path, type(error).__name__)
            raise SEPackSourceLockError(
                f"Cannot read the lock {path}.",
                "Check that it is a YAML file in UTF-8, or restore it from version control.",
            ) from error
        if not isinstance(data, dict):
            self.logger.error("The lock %s is not a mapping.", path)
            raise SEPackSourceLockError(
                f"The lock {path} is not a mapping.",
                "Write a top key packs, or restore the lock from version control.",
            )
        try:
            lock = PackLock.model_validate(data)
        except (SEInvalidPackLockException, SEInvalidPackPinException) as error:
            self.logger.error("Invalid lock %s: %s.", path, type(error).__name__)
            raise SEPackSourceLockError(
                f"Invalid lock {path}: {error.cause}",
                "Fix the pin named, or restore the lock from version control.",
            ) from error
        except ValidationError as error:
            first = error.errors()[0]
            location = ".".join(str(part) for part in first["loc"]) or self.FILE_NAME
            self.logger.error("Invalid lock %s at %s.", path, location)
            raise SEPackSourceLockError(
                f"Invalid lock {path} at {location}.",
                "Fix the field named, or restore the lock from version control.",
            ) from error
        self.logger.info("Read the lock %s.", path)
        return lock

    def render(self, lock: PackLock) -> str:
        """Render a lock as YAML text.

        Args:
            lock (PackLock): The lock to render.

        Returns:
            str: The text, with the one key ``packs``, sorted keys, no ``None`` field and one final line end.
        """
        data = lock.model_dump(mode="json", exclude_none=True)
        self.logger.debug("Rendering the lock.")
        return yaml.safe_dump(data, sort_keys=True, default_flow_style=False, allow_unicode=True, width=1_000_000)

    def write(self, root: Path, lock: PackLock) -> None:
        """Write the lock through a temporary file, so a failure leaves the previous lock whole.

        Args:
            root (Path): The project root.
            lock (PackLock): The lock to write.

        Raises:
            SEPackSourceWriteError: If the lock cannot be written.
        """
        path = self.location(root)
        temporary = path.with_name(f"{self.FILE_NAME}.{uuid.uuid4().hex[:8]}.tmp")
        data = self.render(lock).encode("utf-8")
        try:
            temporary.write_bytes(data)
            os.replace(temporary, path)
        except OSError as error:
            temporary.unlink(missing_ok=True)
            self.logger.error("Cannot write %s: %s.", path, type(error).__name__)
            raise SEPackSourceWriteError(
                f"Cannot write the lock {path}.",
                "Check that you may write to the project folder.",
            ) from error
        self.logger.info("Wrote the lock %s.", path)
