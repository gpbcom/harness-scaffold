from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, NoReturn, Optional, Tuple

# Third-party imports
import yaml
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.config.company.exception import (
    SECompanyLevelHashError,
    SECompanyLevelInvalidError,
    SECompanyLevelPinError,
    SECompanyLevelUnreadableError,
    SECompanyLevelUnsignedError,
)
from hscaffold.core.exception import SEException
from hscaffold.core.file.digest.digest import FolderDigest
from hscaffold.model.core.config.company.company import CompanyConfig
from hscaffold.model.core.config.company.exception import SEInvalidCompanyConfigException
from hscaffold.model.core.config.company.reference.reference import CompanyReference
from hscaffold.model.extension.registry.source.enums import PackKind
from hscaffold.model.extension.registry.source.lock.lock import PackLock
from hscaffold.model.extension.registry.source.pin.pin import PackPin


class CompanyLevelFile:
    """The company configuration of a project, read from its pack store and checked against its lock.

    Attributes:
        LOCK_FILE (ClassVar[str]): The name of the lock file, below the project root.
        STORE_PARTS (ClassVar[Tuple[str, ...]]): The folders of the company packs, below the project root.
        root (Path): The project root.
        digest (FolderDigest): What hashes the company folder.
        logger (Logger): The logger of the class.

    Notes:
        - **A caller that writes a whole loaded configuration back would copy the company's keys into the project**:
          ``HarnessConfigFile.write_keys`` is the way to change one key.
        - **No value, YAML text or credential is ever logged**, only paths, key names and type names.
    """

    LOCK_FILE: ClassVar[str] = "hscaffold.lock"
    STORE_PARTS: ClassVar[Tuple[str, ...]] = (".hscaffold", "packs", "company")

    def __init__(self, root: Path, digest: Optional[FolderDigest] = None, logger: Optional[Logger] = None) -> None:
        """Create the reader of a project's company level.

        Args:
            root (Path): The project root.
            digest (Optional[FolderDigest]): What hashes the company folder, a new one by default.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.root = root
        self.digest = digest if digest else FolderDigest()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _refuse_pin(self, reason: str, cause: Optional[BaseException] = None) -> NoReturn:
        """Log and raise the refusal of the company pin.

        Args:
            reason (str): What is wrong with the lock.
            cause (Optional[BaseException]): The error that led to the refusal.

        Raises:
            SECompanyLevelPinError: Always.
        """
        lock = self.root / self.LOCK_FILE
        self.logger.error("The lock %s does not pin the company level of extends.", lock)
        raise SECompanyLevelPinError(
            f"The company level of extends is not pinned: {lock} {reason}.",
            "Run hscaffold company update.",
        ) from cause

    ############################
    # Publicly Exposed Methods #
    ############################

    def folder(self, name: str) -> Path:
        """Give the folder of a company pack.

        Args:
            name (str): The name of its pin.

        Returns:
            Path: The folder in the pack store.
        """
        return self.root.joinpath(*self.STORE_PARTS, name)

    def pin(self, reference: CompanyReference) -> PackPin:
        """Find the pin of the company level in the lock.

        Args:
            reference (CompanyReference): What the project extends.

        Returns:
            PackPin: The company pin.

        Raises:
            SECompanyLevelPinError: If the lock is missing, unreadable or invalid, holds no single company pin, or
                its pin differs from the reference.
            SECompanyLevelUnsignedError: If the pin is unsigned.
        """
        path = self.root / self.LOCK_FILE
        self.logger.debug("Reading the company pin of %s.", path)
        try:
            data: JsonValue = yaml.safe_load(path.read_text(encoding="utf-8"))
            lock = PackLock.model_validate(data)
        except (OSError, UnicodeDecodeError, yaml.YAMLError, ValidationError, SEException) as error:
            self._refuse_pin(f"cannot be read as a lock ({type(error).__name__})", error)
        pins = [pin for pin in lock.packs if pin.kind == PackKind.COMPANY]
        if len(pins) != 1:
            self._refuse_pin(f"holds {len(pins)} company pins instead of one")
        pin = pins[0]
        if pin.source != reference.url or pin.version != reference.version:
            self._refuse_pin("pins another source or version")
        if not pin.signed:
            self.logger.error("The company pin of %s is unsigned.", path)
            raise SECompanyLevelUnsignedError(
                f"The company pin {pin.name} of {path} is unsigned.",
                "Sign the tag of the company repository, then run hscaffold company update.",
            )
        return pin

    def parse(self, folder: Path, source: str, name: str) -> CompanyConfig:
        """Read the company configuration of a folder.

        Args:
            folder (Path): The folder that holds the company ``harness.yaml``.
            source (str): The ``extends`` text the configuration is read for.
            name (str): The name of its pin.

        Returns:
            CompanyConfig: The company configuration.

        Raises:
            SECompanyLevelUnreadableError: If the file is missing, unreadable, not UTF-8, not YAML or no mapping.
            SECompanyLevelInvalidError: If the model refuses a key or a value.
        """
        path = folder / CompanyConfig.FILE_NAME
        self.logger.debug("Reading the company configuration %s.", path)
        action = "Check that it is a YAML mapping in UTF-8, then run hscaffold company update."
        try:
            data: JsonValue = yaml.safe_load(path.read_text(encoding="utf-8"))
        except (OSError, UnicodeDecodeError, yaml.YAMLError) as error:
            self.logger.error("Cannot read %s: %s.", path, type(error).__name__)
            raise SECompanyLevelUnreadableError(f"Cannot read {path}.", action) from error
        settings = {} if data is None else data
        if not isinstance(settings, dict):
            self.logger.error("The file %s holds no mapping.", path)
            raise SECompanyLevelUnreadableError(f"The file {path} holds no mapping.", action)
        locked = settings.pop(CompanyConfig.LOCKED_KEY, None)
        overrides = folder / CompanyConfig.OVERRIDES_FOLDER
        below = overrides.is_dir() and overrides.is_relative_to(self.root)
        try:
            company = CompanyConfig.model_validate(
                {
                    "source": source,
                    "name": name,
                    "settings": settings,
                    "locked": locked,
                    "overrides": overrides.relative_to(self.root).as_posix() if below else None,
                }
            )
        except SEInvalidCompanyConfigException as error:
            self.logger.error("Refused %s: %s.", path, type(error).__name__)
            raise SECompanyLevelInvalidError(f"{path}: {error.cause}", error.action) from error
        except ValidationError as error:
            self.logger.error("Refused %s: %s.", path, type(error).__name__)
            raise SECompanyLevelInvalidError(
                f"Invalid {path}: it holds a value that is no JSON value.",
                "Use only mappings, lists, texts, numbers and booleans.",
            ) from error
        self.logger.debug("Read the company configuration %s.", path)
        return company

    def read(self, reference: CompanyReference) -> CompanyConfig:
        """Read the company level a project extends, once its pin and hash are checked.

        Args:
            reference (CompanyReference): What the project extends.

        Returns:
            CompanyConfig: The company configuration.

        Raises:
            SECompanyLevelPinError: If the lock does not pin the reference.
            SECompanyLevelUnsignedError: If the pin is unsigned.
            SECompanyLevelHashError: If the folder differs from the pinned hash.
            SECompanyLevelUnreadableError: If the company file cannot be read as a mapping.
            SECompanyLevelInvalidError: If the company configuration is invalid.
            SEFolderDigestError: If the folder holds a link or a file that cannot be read.
        """
        pin = self.pin(reference)
        folder = self.folder(pin.name)
        if self.digest.hash_of(folder) != pin.hash:
            lock = self.root / self.LOCK_FILE
            self.logger.error("The folder %s differs from the hash of %s.", folder, lock)
            raise SECompanyLevelHashError(
                f"The folder {folder} differs from the hash pinned in {lock}.",
                "Run hscaffold company update.",
            )
        company = self.parse(folder, reference.text, pin.name)
        self.logger.info("Read the company level %s.", pin.name)
        return company
