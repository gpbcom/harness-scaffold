from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional

# Third-party imports
import yaml
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.config.app.exception import SEAppConfigUnreadable
from hscaffold.core.config.app.file import AppConfigFile
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.extension.catalog.exception import (
    SECatalogInvalid,
    SECatalogMissing,
    SECatalogUnparsable,
    SECatalogUnreadable,
)
from hscaffold.model.extension.catalog.provider.provider import ProviderCatalog


class ProviderCatalogFile:
    """Reads the model catalogue of one provider: a section of ``app.yaml``, or a file ``<provider>.yaml`` of a folder.

    Attributes:
        SUFFIX (ClassVar[str]): The suffix of a catalogue file of a folder.
        SECTION (ClassVar[str]): The section of ``app.yaml`` that holds the catalogue of each provider.
        folder (Optional[Path]): The folder that holds the catalogue files, ``None`` for the section of ``app.yaml``.
        app_config (AppConfigFile): The reader of ``app.yaml``.
        logger (Logger): The logger of the file.

    Notes:
        - ``app.yaml`` is read when a catalogue is asked for, never when the reader is created.
        - **No value of the file and no YAML text is ever logged**, only paths and type names.
    """

    SUFFIX: ClassVar[str] = ".yaml"
    SECTION: ClassVar[str] = "model-catalog"

    def __init__(self, folder: Optional[Path] = None, logger: Optional[Logger] = None) -> None:
        """Create the reader of the catalogues of a folder.

        Args:
            folder (Optional[Path]): The folder of the catalogue files, the section of ``app.yaml`` by default.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.folder = folder
        self.app_config = AppConfigFile()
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

    def _section(self, provider: str) -> JsonValue:
        """Give the catalogue of a provider from the section of ``app.yaml``.

        Args:
            provider (str): The id of the provider.

        Returns:
            JsonValue: The data of the provider.

        Raises:
            SECatalogMissing: If the section holds no such provider.
            SECatalogUnreadable: If ``app.yaml`` cannot be read.
        """
        path = self.app_config.path
        try:
            data = self.app_config.find(self.SECTION, provider)
        except SEAppConfigUnreadable as error:
            self.logger.error("Cannot read %s: %s.", path, type(error).__name__)
            raise SECatalogUnreadable(
                f"Cannot read {path}.",
                "Check that it is a file in UTF-8 that you may read.",
            ) from error
        if data is None:
            self.logger.error("The section %s of %s has no %s.", self.SECTION, path, provider)
            raise SECatalogMissing(
                f"The section {self.SECTION} of {path} has no catalogue for {provider}.",
                "Add it to app.yaml, or restore it from the package.",
            )
        return data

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
            Path: The path of its file in the folder, or ``app.yaml`` when there is no folder.
        """
        if self.folder is None:
            self.logger.debug("The catalogue of %s is a section of app.yaml.", provider)
            return self.app_config.path
        return self.folder / f"{provider}{self.SUFFIX}"

    def providers(self) -> List[str]:
        """List the providers that have a catalogue.

        Returns:
            List[str]: The sorted provider ids, empty when the folder does not exist.

        Raises:
            SECatalogUnreadable: If ``app.yaml`` cannot be read.
        """
        if self.folder is None:
            try:
                section = self.app_config.find(self.SECTION)
            except SEAppConfigUnreadable as error:
                self.logger.error("Cannot read %s.", self.app_config.path)
                raise SECatalogUnreadable(
                    f"Cannot read {self.app_config.path}.",
                    "Check that it is a file in UTF-8 that you may read.",
                ) from error
            return sorted(section) if isinstance(section, dict) else []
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
            SECatalogMissing: If the file or the section does not exist.
            SECatalogUnreadable: If the path is a folder, cannot be read or is not UTF-8.
            SECatalogUnparsable: If the text is not valid YAML.
            SECatalogInvalid: If the data does not validate or names another provider.
        """
        path = self.path(provider)
        if self.folder is None:
            catalog = self._validate(path, provider, self._section(provider))
        else:
            catalog = self._validate(path, provider, self._parse(path, self._read(path)))
        self.logger.info("Read %s.", path)
        return catalog
