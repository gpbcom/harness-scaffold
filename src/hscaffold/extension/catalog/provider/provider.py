from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional

# Third-party imports
import yaml
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.extension.catalog.exception import (
    SECatalogInvalid,
    SECatalogMissing,
    SECatalogUnparsable,
    SECatalogUnreadable,
)
from hscaffold.model.extension.catalog.provider.provider import ProviderCatalog


class ProviderCatalogFile:
    """Reads the model catalogue of one provider, one YAML file per provider named ``<provider>.yaml``.

    Attributes:
        SUFFIX (ClassVar[str]): The suffix of a catalogue file.
        DATA_FOLDER (ClassVar[str]): The name of the packaged folder of the catalogues.
        folder (Path): The folder that holds the catalogue files.
        logger (Logger): The logger of the file.

    Notes:
        - **No value of the file and no YAML text is ever logged**, only paths and type names.
    """

    SUFFIX: ClassVar[str] = ".yaml"
    DATA_FOLDER: ClassVar[str] = "data"

    def __init__(self, folder: Optional[Path] = None, logger: Optional[Logger] = None) -> None:
        """Create the reader of the catalogues of a folder.

        Args:
            folder (Optional[Path]): The folder of the catalogue files, the packaged one by default.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.folder = folder if folder is not None else Path(__file__).resolve().parents[1] / self.DATA_FOLDER
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _read(self, path: Path) -> str:
        """Read the text of the file as UTF-8.

        Args:
            path (Path): The file to read.

        Returns:
            str: The text of the file.

        Raises:
            SECatalogMissing: If the path does not exist.
            SECatalogUnreadable: If the path is a folder, cannot be read or is not UTF-8.
        """
        self.logger.debug("Reading %s.", path)
        if not path.exists():
            self.logger.error("The file %s does not exist.", path)
            raise SECatalogMissing(
                f"The file {path} does not exist.",
                "Create it, or restore it from the package.",
            )
        try:
            return path.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError) as error:
            self.logger.error("Cannot read %s: %s.", path, type(error).__name__)
            raise SECatalogUnreadable(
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
            SECatalogUnparsable: If the text is not valid YAML.
        """
        self.logger.debug("Parsing %s.", path)
        try:
            data: JsonValue = yaml.safe_load(text)
        except yaml.YAMLError as error:
            self.logger.error("Cannot parse %s: %s.", path, type(error).__name__)
            raise SECatalogUnparsable(
                f"Cannot parse {path}.",
                "Fix the YAML syntax of the file.",
            ) from error
        return data

    def _validate(self, path: Path, provider: str, data: JsonValue) -> ProviderCatalog:
        """Validate parsed data against the catalogue model and the provider asked for.

        Args:
            path (Path): The file the data comes from, named in the refusal.
            provider (str): The provider the file must describe.
            data (JsonValue): The parsed content of the file.

        Returns:
            ProviderCatalog: The validated catalogue.

        Raises:
            SECatalogInvalid: If the data does not validate or names another provider.
        """
        self.logger.debug("Validating %s.", path)
        try:
            catalog = ProviderCatalog.model_validate(data)
        except SEInvalidModelException as error:
            self.logger.error("Refused %s: %s.", path, type(error).__name__)
            raise SECatalogInvalid(f"{path}: {error.cause}", error.action) from error
        except ValidationError as error:
            first = error.errors()[0]
            location = ".".join(str(part) for part in first["loc"]) or "the file"
            self.logger.error("Invalid %s in %s.", location, path)
            raise SECatalogInvalid(
                f"Invalid {location} in {path}.",
                "Check the file against the schema of the catalogue.",
            ) from error
        if catalog.provider != provider:
            self.logger.error("The provider key of %s differs from %s.", path, provider)
            raise SECatalogInvalid(
                f"The provider key of {path} is not {provider!r}.",
                "Set the provider key to the name of the file.",
            )
        return catalog

    ############################
    # Publicly Exposed Methods #
    ############################

    def path(self, provider: str) -> Path:
        """Give the path of the catalogue file of a provider.

        Args:
            provider (str): The id of the provider.

        Returns:
            Path: The path of its file in the folder.
        """
        return self.folder / f"{provider}{self.SUFFIX}"

    def providers(self) -> List[str]:
        """List the providers that have a catalogue file in the folder.

        Returns:
            List[str]: The sorted provider ids, empty when the folder does not exist.
        """
        if not self.folder.is_dir():
            self.logger.debug("The folder %s does not exist.", self.folder)
            return []
        return sorted(path.stem for path in self.folder.glob(f"*{self.SUFFIX}"))

    def read(self, provider: str) -> ProviderCatalog:
        """Read, parse and validate the catalogue of one provider.

        Args:
            provider (str): The id of the provider.

        Returns:
            ProviderCatalog: The validated catalogue.

        Raises:
            SECatalogMissing: If the file does not exist.
            SECatalogUnreadable: If the path is a folder, cannot be read or is not UTF-8.
            SECatalogUnparsable: If the text is not valid YAML.
            SECatalogInvalid: If the data does not validate or names another provider.
        """
        path = self.path(provider)
        catalog = self._validate(path, provider, self._parse(path, self._read(path)))
        self.logger.info("Read %s.", path)
        return catalog
