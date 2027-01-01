from __future__ import annotations

# Standard library imports
import json
from hashlib import sha256
from importlib.metadata import PackageNotFoundError
from logging import Logger, getLogger
from pathlib import Path, PurePosixPath
from typing import ClassVar, List, Optional, Set

# Third-party imports
from pydantic import JsonValue

# First-party imports
from hscaffold.core.terminal.version.version import PackageVersion
from hscaffold.extension.pack.pack import LanguagePack
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.module.setup.generation.pack.set import PackSet
from hscaffold.module.ticket.verdict.fingerprint.fingerprint import CodeFingerprint


class SuiteFingerprint:
    """Fingerprint the code of the checks themselves, so that a change to them runs the whole suite (REQ-T06-32).

    Attributes:
        HARNESS_FILE (ClassVar[str]): The configuration file of the harness.
        OVERRIDES_FOLDER (ClassVar[str]): The folder of the project's overrides.
        UNKNOWN_VERSION (ClassVar[str]): What stands for the version of an engine that is not installed.
        tree (Path): The merged tree the checks run in.
        packs (PackSet): The language packs of a configuration.
        version (PackageVersion): The reader of the engine's version.
        logger (Logger): The logger of the fingerprint.

    Notes:
        - The digest covers the engine's version, each pack with the commands of its toolchain, the harness file, its
          overrides and the configuration files in the root and the language folders, never the source files.
        - The files come from each pack's ``config_files`` and ``mergeable_files`` patterns.
        - **No content of a file is ever logged**, only counts.
    """

    HARNESS_FILE: ClassVar[str] = "harness.yaml"
    OVERRIDES_FOLDER: ClassVar[str] = ".hscaffold/overrides/"
    UNKNOWN_VERSION: ClassVar[str] = "unknown"

    def __init__(
        self,
        tree: Path,
        packs: Optional[PackSet] = None,
        version: Optional[PackageVersion] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the fingerprint.

        Args:
            tree (Path): The merged tree the checks run in.
            packs (Optional[PackSet]): The language packs, a default set when ``None``.
            version (Optional[PackageVersion]): The reader of the engine's version, a default one when ``None``.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        self.tree = tree
        self.packs = packs if packs else PackSet()
        self.version = version if version else PackageVersion()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _engine_version(self) -> str:
        """Read the version of the engine.

        Returns:
            str: The installed version, ``UNKNOWN_VERSION`` when the engine is not installed.
        """
        try:
            return self.version.read()
        except PackageNotFoundError:
            self.logger.warning("The version of the engine is unknown, since it is not installed.")
            return self.UNKNOWN_VERSION

    def _configuration_files(self, config: HarnessConfig, pack: LanguagePack) -> Set[str]:
        """Find the configuration files of one pack, directly in the root or in a folder of the pack.

        Args:
            config (HarnessConfig): The configuration.
            pack (LanguagePack): The pack.

        Returns:
            Set[str]: The relative POSIX paths of the files.
        """
        patterns = [*pack.config_files(), *(entry.pattern for entry in pack.mergeable_files())]
        found: Set[str] = set()
        for folder in [".", *self.packs.folders(config, pack)]:
            for path in (self.tree / folder).glob("*"):
                name = path.relative_to(self.tree).as_posix()
                if path.is_file() and any(PurePosixPath(name).match(pattern) for pattern in patterns):
                    found.add(name)
        self.logger.debug("Found %d configuration files of one pack.", len(found))
        return found

    ############################
    # Publicly Exposed Methods #
    ############################

    def files(self, config: HarnessConfig) -> List[str]:
        """Give the paths the digest covers.

        Args:
            config (HarnessConfig): The configuration.

        Returns:
            List[str]: The relative POSIX paths, sorted, each once, a folder ending in ``/``.
        """
        packs = self.packs.packs(config)
        files: Set[str] = {self.HARNESS_FILE, self.OVERRIDES_FOLDER}
        for pack in packs:
            files.update(self._configuration_files(config, pack))
        self.logger.debug("The fingerprint covers %d paths of %d packs.", len(files), len(packs))
        return sorted(files)

    def digest(self, config: HarnessConfig) -> str:
        """Hash the engine's version, the commands of each pack and the files the checks are configured by.

        Args:
            config (HarnessConfig): The configuration.

        Returns:
            str: The hexadecimal SHA-256.

        Notes:
            - The parts are written as one JSON array, so that no two sets of parts give the same input.
        """
        parts: List[JsonValue] = [self._engine_version()]
        packs = self.packs.packs(config)
        for pack in packs:
            description = pack.describe()
            toolchain = self.packs.toolchain(config, pack)
            commands: List[JsonValue] = [
                [command.name, list(command.arguments), command.working_folder] for command in pack.commands(toolchain)
            ]
            parts.append([description.id, description.interface_version, toolchain, commands])
        parts.append(CodeFingerprint(self.tree).digest(self.files(config)))
        self.logger.debug("Took the fingerprint of the checks of %d packs.", len(packs))
        return sha256(json.dumps(parts).encode("utf-8")).hexdigest()
