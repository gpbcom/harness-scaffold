from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path, PurePosixPath
from typing import ClassVar, List, Optional, Sequence

# Third-party imports
from pydantic import ValidationError

# First-party imports
from hscaffold.core.config.app.exception import SEAppConfigSectionMissing, SEAppConfigUnreadable
from hscaffold.core.config.app.file import AppConfigFile
from hscaffold.engine.managed.exception import (
    SESettingsFileUnparsable,
    SESettingsFileUnsupported,
    SESettingsSpecUnreadable,
)
from hscaffold.engine.managed.file.settings.settings import SettingsFile
from hscaffold.engine.managed.file.toml.toml import TomlSettingsFile
from hscaffold.model.engine.managed.drift.report.report import DriftReport
from hscaffold.model.engine.managed.manifest.key.key import ManagedKey
from hscaffold.model.engine.managed.settings.enums import SettingsFormat
from hscaffold.model.engine.managed.settings.part.part import SettingsPart
from hscaffold.model.engine.managed.settings.spec.exception import SEInvalidSettingsSpecException
from hscaffold.model.engine.managed.settings.spec.spec import SettingsSpec


class KeyManagedFile:
    """The one entry point to the files managed key by key: their catalogue and the JSON or TOML dispatch.

    Attributes:
        SECTION (ClassVar[str]): The section of ``app.yaml`` that lists the key-managed files.
        json_file (SettingsFile): The handler of the JSON files.
        toml_file (TomlSettingsFile): The handler of the TOML files.
        app_config (AppConfigFile): The reader of ``app.yaml``.
        logger (Logger): The logger of the file.
        cache (Optional[List[SettingsSpec]]): The specs, once read.

    Notes:
        - **The content of a settings value is never logged**, only paths and counts.
    """

    SECTION: ClassVar[str] = "key-managed-files"

    def __init__(
        self,
        json_file: Optional[SettingsFile] = None,
        toml_file: Optional[TomlSettingsFile] = None,
        app_config: Optional[AppConfigFile] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the entry point to the key-managed files.

        Args:
            json_file (Optional[SettingsFile]): The handler of the JSON files, a new one by default.
            toml_file (Optional[TomlSettingsFile]): The handler of the TOML files, a new one by default.
            app_config (Optional[AppConfigFile]): The reader of ``app.yaml``, a new one by default.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.json_file = json_file if json_file else SettingsFile()
        self.toml_file = toml_file if toml_file else TomlSettingsFile()
        self.app_config = app_config if app_config else AppConfigFile()
        self.logger = logger if logger else getLogger(__name__)
        self.cache: Optional[List[SettingsSpec]] = None

    ############################
    # Publicly Exposed Methods #
    ############################

    def specs(self) -> List[SettingsSpec]:
        """List the key-managed files of ``app.yaml``, in its order, reading them once.

        Returns:
            List[SettingsSpec]: The specs.

        Raises:
            SESettingsSpecUnreadable: If the section is missing, unreadable or refused by ``SettingsSpec``.
        """
        if self.cache is None:
            try:
                section = self.app_config.section(self.SECTION)
                specs = [SettingsSpec.model_validate(entry) for entry in section] if isinstance(section, list) else None
            except (
                SEAppConfigUnreadable,
                SEAppConfigSectionMissing,
                SEInvalidSettingsSpecException,
                ValidationError,
            ) as error:
                self.logger.error("Cannot read the key-managed files: %s.", type(error).__name__)
                raise SESettingsSpecUnreadable(
                    f"The key-managed files of {self.app_config.path} are unreadable.",
                    "Reinstall the engine, as the file is part of it.",
                ) from error
            if specs is None:
                self.logger.error("The key-managed files of %s are not a list.", self.app_config.path)
                raise SESettingsSpecUnreadable(
                    f"The key-managed files of {self.app_config.path} are not a list.",
                    "Reinstall the engine, as the file is part of it.",
                )
            self.cache = specs
            self.logger.debug("Read %d key-managed files.", len(specs))
        return list(self.cache)

    def spec(self, path: str) -> Optional[SettingsSpec]:
        """Give the spec of a path.

        Args:
            path (str): The file's path relative to the root, a backslash read as ``/``.

        Returns:
            Optional[SettingsSpec]: The spec, or ``None`` for a file managed whole.

        Raises:
            SESettingsSpecUnreadable: If the catalogue cannot be read.
        """
        wanted = path.replace("\\", SettingsSpec.PATH_SEPARATOR)
        found = next((spec for spec in self.specs() if spec.path == wanted), None)
        self.logger.debug("%s is managed %s.", wanted, "key by key" if found else "whole")
        return found

    def handler(self, path: str) -> SettingsFile:
        """Give the handler of a path, chosen by its suffix.

        Args:
            path (str): The file's path relative to the root.

        Returns:
            SettingsFile: The TOML handler for a ``.toml`` path, the JSON handler for a ``.json`` path.

        Raises:
            SESettingsFileUnsupported: If the path ends in neither ``.json`` nor ``.toml``.
        """
        suffix = PurePosixPath(path.replace("\\", SettingsSpec.PATH_SEPARATOR)).suffix
        if suffix == f".{SettingsFormat.TOML.value}":
            self.logger.debug("%s is handled as TOML.", path)
            return self.toml_file
        if suffix == f".{SettingsFormat.JSON.value}":
            self.logger.debug("%s is handled as JSON.", path)
            return self.json_file
        self.logger.error("%s is neither a JSON nor a TOML file.", path)
        raise SESettingsFileUnsupported(
            f"{path} is neither a JSON nor a TOML file.",
            "Give a path that ends in .json or .toml.",
        )

    def part(self, path: str, content: bytes) -> SettingsPart:
        """Read the harness's part of a render.

        Args:
            path (str): The file's path relative to the root, with ``/``.
            content (bytes): The rendered file, in UTF-8 with or without a byte order mark.

        Returns:
            SettingsPart: The part of the path.

        Raises:
            SESettingsFileUnparsable: If the content is not UTF-8, or cannot be parsed.
            SESettingsFileUnsupported: If the path ends in neither ``.json`` nor ``.toml``.
        """
        handler = self.handler(path)
        try:
            text = content.decode("utf-8-sig")
        except UnicodeDecodeError as error:
            self.logger.error("The render of %s is not UTF-8.", path)
            raise SESettingsFileUnparsable(
                f"{path} is not in UTF-8.",
                "Save the template in UTF-8, then run the command again.",
            ) from error
        part = handler.parse(path, text)
        self.logger.debug("Read the part of %s.", path)
        return part

    def keys(self, part: SettingsPart) -> List[ManagedKey]:
        """List the keys of a part, each with the hash of its value.

        Args:
            part (SettingsPart): The harness's part of a file.

        Returns:
            List[ManagedKey]: The keys, sorted.

        Raises:
            SESettingsFileUnsupported: If the path of the part ends in neither ``.json`` nor ``.toml``.
        """
        keys = self.handler(part.path).managed_keys(part.model_dump()["data"])
        self.logger.debug("%s holds %d managed keys.", part.path, len(keys))
        return keys

    def digest(self, part: SettingsPart) -> str:
        """Compute the digest that the manifest entry of a part holds.

        Args:
            part (SettingsPart): The harness's part of a file.

        Returns:
            str: The ``sha256:`` digest.

        Raises:
            SESettingsFileUnsupported: If the path of the part ends in neither ``.json`` nor ``.toml``.
        """
        digest = self.handler(part.path).digest(part.model_dump()["data"])
        self.logger.debug("Digested the part of %s.", part.path)
        return digest

    def write(self, root: Path, part: SettingsPart) -> bool:
        """Merge a part into its file.

        Args:
            root (Path): The root of the scope.
            part (SettingsPart): The harness's part of a file.

        Returns:
            bool: ``True`` when the file was written.

        Raises:
            SESettingsFileUnsupported: If the path of the part ends in neither ``.json`` nor ``.toml``.
            SESettingsFileUnreadable: If the file cannot be read.
            SESettingsFileUnparsable: If the file cannot be parsed.
            SESettingsFileUnwritable: If the file cannot be written.
        """
        written = self.handler(part.path).upgrade(root / part.path, part.model_dump()["data"])
        self.logger.debug("Merged the part of %s, written: %s.", part.path, written)
        return written

    def drift(self, root: Path, path: str, keys: Sequence[ManagedKey]) -> DriftReport:
        """Check the managed keys of a file, without writing.

        Args:
            root (Path): The root of the scope.
            path (str): The file's path relative to the root, with ``/``.
            keys (Sequence[ManagedKey]): The keys the harness wrote.

        Returns:
            DriftReport: The findings of the file.

        Raises:
            SESettingsFileUnsupported: If the path ends in neither ``.json`` nor ``.toml``.
        """
        report = self.handler(path).key_drift(root, path, keys)
        self.logger.debug("Checked %s: %d findings.", path, len(report.findings))
        return report

    def uninstall(self, root: Path, path: str, keys: Sequence[ManagedKey]) -> bool:
        """Remove the managed keys of a file that still hold the value written.

        Args:
            root (Path): The root of the scope.
            path (str): The file's path relative to the root, with ``/``.
            keys (Sequence[ManagedKey]): The keys the harness wrote.

        Returns:
            bool: ``True`` when the disk changed.

        Raises:
            SESettingsFileUnsupported: If the path ends in neither ``.json`` nor ``.toml``.
            SESettingsFileUnreadable: If the file cannot be read.
            SESettingsFileUnparsable: If the file cannot be parsed.
            SESettingsFileUnwritable: If the file cannot be written or removed.
        """
        changed = self.handler(path).remove_keys(root / path, keys)
        self.logger.debug("Uninstalled from %s, changed: %s.", path, changed)
        return changed
