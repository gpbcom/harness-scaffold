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
from hscaffold.extension.registry.source.exception import SEPackSourceNotNeutralError, SEPackSourceReadError
from hscaffold.extension.registry.source.store.digest.digest import ContentDigest
from hscaffold.model.extension.registry.source.vendor.exception import SEInvalidVendorCatalogException
from hscaffold.model.extension.registry.source.vendor.vendor import VendorCatalog


class NeutralityCheck:
    """The check that a workflow pack names no provider, AI coding tool or model (BR-F5-13).

    Attributes:
        CATALOG_NAME (ClassVar[str]): The name of the catalogue of words, beside this module.
        vendors (Optional[VendorCatalog]): The words, read on first use when not given.
        digest (ContentDigest): Lists the files of a pack.
        logger (Logger): The logger of the class.

    Notes:
        - A word matches as a whole word, case-insensitively: it is bounded by characters that are no letter and no
          digit.
        - **No content of a file is ever logged.**
    """

    CATALOG_NAME: ClassVar[str] = "vendor.yaml"

    def __init__(self, vendors: Optional[VendorCatalog] = None, logger: Optional[Logger] = None) -> None:
        """Create the check.

        Args:
            vendors (Optional[VendorCatalog]): The words to look for, or ``None`` to read ``vendor.yaml``.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.vendors = vendors
        self.digest = ContentDigest()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _load(self) -> VendorCatalog:
        """Give the catalogue, reading ``vendor.yaml`` the first time.

        Returns:
            VendorCatalog: The catalogue of words.

        Raises:
            SEPackSourceReadError: If the file cannot be read or is invalid.
        """
        if self.vendors is not None:
            return self.vendors
        path = Path(__file__).with_name(self.CATALOG_NAME)
        try:
            data = yaml.safe_load(path.read_text(encoding="utf-8"))
            self.vendors = VendorCatalog.model_validate(data)
        except (OSError, UnicodeDecodeError, yaml.YAMLError, SEInvalidVendorCatalogException, ValidationError) as error:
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

    def words(self) -> List[str]:
        """Give the words a workflow pack may not hold.

        Returns:
            List[str]: The words of the catalogue.

        Raises:
            SEPackSourceReadError: If ``vendor.yaml`` cannot be read or is invalid.
        """
        return self._load().words()

    def ensure_neutral(self, folder: Path) -> None:
        """Check that no file below a folder names a provider, a tool or a model.

        Args:
            folder (Path): The folder of the pack.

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
        for name in self.digest.files(folder):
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
