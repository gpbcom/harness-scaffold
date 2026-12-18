from __future__ import annotations

# Standard library imports
import re
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional

# Third-party imports
import yaml
from pydantic import ValidationError

# First-party imports
from hscaffold.core.config.app.exception import SEAppConfigSectionMissing, SEAppConfigUnreadable
from hscaffold.core.config.app.file import AppConfigFile
from hscaffold.extension.registry.source.exception import (
    SEPackSourceManifestError,
    SEPackSourceNotNeutralError,
    SEPackSourceReadError,
)
from hscaffold.model.extension.registry.source.manifest.exception import SEInvalidPackManifestException
from hscaffold.model.extension.registry.source.manifest.manifest import PackManifest
from hscaffold.model.extension.registry.source.vendor.exception import SEInvalidVendorCatalogException
from hscaffold.model.extension.registry.source.vendor.vendor import VendorCatalog


class PackManifestFile:
    """The manifest ``hscaffold-pack.yaml`` of a pack checkout, and the check that its files are neutral (BR-F5-13).

    Attributes:
        VENDOR_SECTION (ClassVar[str]): The section of ``app.yaml`` that holds the vendor words.
        vendors (Optional[VendorCatalog]): The vendor words, read on first use when not given.
        logger (Logger): The logger of the class.

    Notes:
        - A neutral pack names no provider, AI coding tool or model. A word matches as a whole word,
          case-insensitively: it is bounded by characters that are no letter and no digit.
        - **No content of a file is ever logged**, only paths and type names.
    """

    VENDOR_SECTION: ClassVar[str] = "vendor-words"

    def __init__(self, vendors: Optional[VendorCatalog] = None, logger: Optional[Logger] = None) -> None:
        """Create the reader.

        Args:
            vendors (Optional[VendorCatalog]): The vendor words, or ``None`` to read ``vendor-words`` of ``app.yaml``.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.vendors = vendors
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _catalog(self) -> VendorCatalog:
        """Give the catalogue, reading ``app.yaml`` the first time.

        Returns:
            VendorCatalog: The catalogue of words.

        Raises:
            SEPackSourceReadError: If the file cannot be read or is invalid.
        """
        if self.vendors is not None:
            return self.vendors
        config = AppConfigFile()
        path = config.path
        try:
            self.vendors = VendorCatalog.model_validate(config.section(self.VENDOR_SECTION))
        except (
            SEAppConfigUnreadable,
            SEAppConfigSectionMissing,
            SEInvalidVendorCatalogException,
            ValidationError,
        ) as error:
            self.logger.error("Cannot load %s: %s.", path, type(error).__name__)
            raise SEPackSourceReadError(
                f"Cannot read the vendor catalogue {path}.",
                "Reinstall the engine, as the catalogue is part of it.",
            ) from error
        self.logger.debug("Loaded the vendor catalogue %s.", path)
        return self.vendors

    ############################
    # Publicly Exposed Methods #
    ############################

    def load(self, checkout: Path) -> PackManifest:
        """Read and validate the manifest of a checkout.

        Args:
            checkout (Path): The folder of the pack.

        Returns:
            PackManifest: The validated manifest.

        Raises:
            SEPackSourceManifestError: If the file is missing, unreadable, not YAML, not a mapping or invalid.
        """
        path = checkout / PackManifest.FILE_NAME
        if not path.exists():
            self.logger.error("The manifest %s does not exist.", path)
            raise SEPackSourceManifestError(
                f"The pack has no {PackManifest.FILE_NAME} at {path}.",
                f"Add a {PackManifest.FILE_NAME} with the kind, the name and the engine range of the pack.",
            )
        try:
            data = yaml.safe_load(path.read_text(encoding="utf-8"))
        except (OSError, UnicodeDecodeError, yaml.YAMLError) as error:
            self.logger.error("Cannot read %s: %s.", path, type(error).__name__)
            raise SEPackSourceManifestError(
                f"Cannot read {PackManifest.FILE_NAME} at {path}.",
                "Check that it is a YAML file in UTF-8.",
            ) from error
        if not isinstance(data, dict):
            self.logger.error("The manifest %s is not a mapping.", path)
            raise SEPackSourceManifestError(
                f"{PackManifest.FILE_NAME} at {path} is not a mapping.",
                "Write the kind, the name and the engine range as keys.",
            )
        try:
            manifest = PackManifest.model_validate(data)
        except SEInvalidPackManifestException as error:
            self.logger.error("Invalid manifest %s: %s.", path, type(error).__name__)
            raise SEPackSourceManifestError(
                f"Invalid {PackManifest.FILE_NAME} at {path}: {error.cause}",
                "Fix the field named in the manifest of the pack.",
            ) from error
        except ValidationError as error:
            first = error.errors()[0]
            location = ".".join(str(part) for part in first["loc"]) or PackManifest.FILE_NAME
            self.logger.error("Invalid manifest %s at %s.", path, location)
            raise SEPackSourceManifestError(
                f"Invalid {PackManifest.FILE_NAME} at {path}, at {location}.",
                "Fix the field named in the manifest of the pack.",
            ) from error
        self.logger.info("Loaded the manifest %s.", path)
        return manifest

    def words(self) -> List[str]:
        """Give the words a workflow pack may not hold.

        Returns:
            List[str]: The words of the catalogue.

        Raises:
            SEPackSourceReadError: If ``app.yaml`` cannot be read or is invalid.
        """
        return self._catalog().words()

    def ensure_neutral(self, folder: Path, names: List[str]) -> None:
        """Check that no file of a pack names a provider, a tool or a model.

        Args:
            folder (Path): The folder of the pack.
            names (List[str]): The files of the pack, as ``PackStore.files`` lists them.

        Raises:
            SEPackSourceNotNeutralError: At the first word found, naming the file and the word.
            SEPackSourceReadError: If a file cannot be read, or the catalogue is unavailable.
        """
        words = sorted(self.words(), key=lambda word: (-len(word), word))
        if not words:
            self.logger.debug("The vendor catalogue is empty.")
            return
        alternatives = "|".join(re.escape(word) for word in words)
        pattern = re.compile(rf"(?<![^\W_])(?:{alternatives})(?![^\W_])", re.IGNORECASE)
        for name in names:
            try:
                text = (folder / name).read_bytes().decode("utf-8")
            except UnicodeDecodeError:
                self.logger.debug("Skipped %s, which is not UTF-8 text.", name)
                continue
            except OSError as error:
                self.logger.error("Cannot read %s: %s.", folder / name, type(error).__name__)
                raise SEPackSourceReadError(
                    f"Cannot read the pack file {name} in {folder}.",
                    "Check that you may read every file of the pack.",
                ) from error
            found = pattern.search(text)
            if found:
                word = found.group(0).lower()
                self.logger.error("The pack file %s names a vendor word.", name)
                raise SEPackSourceNotNeutralError(
                    f"The pack file {name} names the vendor word {word}.",
                    "Name a tier or a reasoning level instead of a provider, a tool or a model.",
                )
        self.logger.info("The pack at %s is neutral.", folder)
