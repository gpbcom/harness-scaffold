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
from hscaffold.core.terminal.version.version import PackageVersion
from hscaffold.engine.orchestrator.pack.exception import (
    SEWorkflowPackEngineExcluded,
    SEWorkflowPackInvalid,
    SEWorkflowPackMissing,
    SEWorkflowPackUnreadable,
)
from hscaffold.engine.orchestrator.pack.kind.registry import StepKindRegistry
from hscaffold.model.engine.orchestrator.pack.pack import WorkflowPack


class WorkflowPackFile:
    """Reads a workflow pack, a section of ``app.yaml`` or a file ``<name>.yaml`` of a folder, and checks it.

    Attributes:
        SECTION (ClassVar[str]): The section of ``app.yaml`` that holds the shipped packs.
        SUFFIX (ClassVar[str]): The suffix of a pack file of a folder.
        folder (Optional[Path]): The folder that holds the pack files, ``None`` for the section of ``app.yaml``.
        version (Optional[str]): The running engine's version, ``None`` to read the installed one.
        app_config (AppConfigFile): The reader of ``app.yaml``.
        logger (Logger): The logger of the file.

    Notes:
        - ``app.yaml`` and the installed version are read only when a pack is asked for.
        - **No value of the file and no YAML text is logged by this class**, only paths, names and type names.
    """

    SECTION: ClassVar[str] = "workflow-pack"
    SUFFIX: ClassVar[str] = ".yaml"

    def __init__(
        self, folder: Optional[Path] = None, version: Optional[str] = None, logger: Optional[Logger] = None
    ) -> None:
        """Create the reader of the packs.

        Args:
            folder (Optional[Path]): The folder of the pack files, the section of ``app.yaml`` by default.
            version (Optional[str]): The running engine's version, the installed one by default.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.folder = folder
        self.version = version
        self.app_config = AppConfigFile()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _section(self, name: str) -> JsonValue:
        """Give the data of a pack from the section of ``app.yaml``.

        Args:
            name (str): The name of the pack.

        Returns:
            JsonValue: The data of the pack.

        Raises:
            SEWorkflowPackMissing: If the section holds no such pack.
            SEWorkflowPackUnreadable: If ``app.yaml`` cannot be read.
        """
        path = self.app_config.path
        self.logger.debug("Looking for the pack %s in %s.", name, path)
        try:
            data = self.app_config.find(self.SECTION, name)
        except SEAppConfigUnreadable as error:
            self.logger.error("Cannot read %s: %s.", path, type(error).__name__)
            raise SEWorkflowPackUnreadable(
                f"Cannot read {path}.",
                "Check that it is a YAML file in UTF-8 that you may read.",
            ) from error
        if data is None:
            self.logger.error("No workflow pack %s in %s.", name, path)
            raise SEWorkflowPackMissing(
                f"There is no workflow pack {name} in {path}.",
                "Ask for a pack that exists, or add it.",
            )
        return data

    def _load(self, name: str, path: Path) -> JsonValue:
        """Read and parse the file of a pack of the folder.

        Args:
            name (str): The name of the pack.
            path (Path): The file of the pack.

        Returns:
            JsonValue: The parsed data.

        Raises:
            SEWorkflowPackMissing: If the file does not exist.
            SEWorkflowPackUnreadable: If the file cannot be read, is not UTF-8 or is not YAML.
        """
        self.logger.debug("Reading %s.", path)
        if not path.exists():
            self.logger.error("No workflow pack %s in %s.", name, path)
            raise SEWorkflowPackMissing(
                f"There is no workflow pack {name} in {path}.",
                "Ask for a pack that exists, or add it.",
            )
        try:
            data: JsonValue = yaml.safe_load(path.read_text(encoding="utf-8"))
        except (OSError, UnicodeDecodeError, yaml.YAMLError) as error:
            self.logger.error("Cannot read %s: %s.", path, type(error).__name__)
            raise SEWorkflowPackUnreadable(
                f"Cannot read {path}.",
                "Check that it is a YAML file in UTF-8 that you may read.",
            ) from error
        return data

    def _check_kinds(self, data: JsonValue) -> None:
        """Check that the engine knows the kind of every step, before the model reads them.

        Args:
            data (JsonValue): The raw pack.

        Raises:
            SEWorkflowPackStepKindUnknown: If a step names a kind the registry lacks.

        Notes:
            - A pack, list of steps, step or kind of the wrong type is left to the model to refuse.
        """
        steps = data.get("steps") if isinstance(data, dict) else None
        if not isinstance(steps, list):
            self.logger.debug("No list of steps to check.")
            return
        registry = StepKindRegistry()
        for step in steps:
            kind = step.get("kind") if isinstance(step, dict) else None
            if isinstance(kind, str):
                registry.require(kind)

    def _validate(self, name: str, path: Path, data: JsonValue) -> WorkflowPack:
        """Validate the data of a pack against the model and the name asked for.

        Args:
            name (str): The name of the pack asked for.
            path (Path): The file the data comes from, named in the log.
            data (JsonValue): The raw pack.

        Returns:
            WorkflowPack: The validated pack.

        Raises:
            SEWorkflowPackInvalid: If the data does not validate or names another pack.
        """
        self.logger.debug("Validating the pack %s.", name)
        try:
            pack = WorkflowPack.model_validate(data)
        except SEInvalidModelException as error:
            self.logger.error("Refused the pack %s of %s: %s.", name, path, type(error).__name__)
            raise SEWorkflowPackInvalid(f"Workflow pack {name} is invalid: {error.cause}", error.action) from error
        except ValidationError as error:
            first = error.errors()[0]
            location = ".".join(str(part) for part in first["loc"]) or "the pack"
            self.logger.error("Refused the pack %s of %s: %s.", name, path, type(error).__name__)
            raise SEWorkflowPackInvalid(
                f"Workflow pack {name} is invalid at {location}: {first['msg']}.",
                "Check the pack against the schema of workflow packs.",
            ) from error
        if pack.name != name:
            self.logger.error("The name of the pack %s of %s differs.", name, path)
            raise SEWorkflowPackInvalid(
                f"The name of workflow pack {name} in {path} is not {name!r}.",
                "Set the name key to the name the pack is filed under.",
            )
        return pack

    def _check_engine(self, pack: WorkflowPack) -> None:
        """Check that the running engine is in the range of a pack.

        Args:
            pack (WorkflowPack): The validated pack.

        Raises:
            SEWorkflowPackEngineExcluded: If the range excludes the engine's version.
        """
        version = self.version if self.version is not None else PackageVersion().read()
        if not pack.engine_range().contains(version):
            self.logger.error("The pack %s excludes the running engine.", pack.name)
            raise SEWorkflowPackEngineExcluded(
                f"Workflow pack {pack.name} runs on engine {pack.engine}, not on {version}.",
                "Update the pack, or use an engine its range holds.",
            )
        self.logger.debug("The pack %s runs on this engine.", pack.name)

    ############################
    # Publicly Exposed Methods #
    ############################

    def path(self, name: str) -> Path:
        """Give the path of the file of a pack.

        Args:
            name (str): The name of the pack.

        Returns:
            Path: The path of its file in the folder, or ``app.yaml`` when there is no folder.
        """
        if self.folder is None:
            self.logger.debug("The pack %s is an entry of app.yaml.", name)
            return self.app_config.path
        return self.folder / f"{name}{self.SUFFIX}"

    def names(self) -> List[str]:
        """List the packs available.

        Returns:
            List[str]: The sorted names, empty when the folder or the section does not exist.

        Raises:
            SEWorkflowPackUnreadable: If ``app.yaml`` cannot be read.
        """
        if self.folder is None:
            try:
                section = self.app_config.find(self.SECTION)
            except SEAppConfigUnreadable as error:
                self.logger.error("Cannot read %s: %s.", self.app_config.path, type(error).__name__)
                raise SEWorkflowPackUnreadable(
                    f"Cannot read {self.app_config.path}.",
                    "Check that it is a YAML file in UTF-8 that you may read.",
                ) from error
            self.logger.debug("Listing the packs of app.yaml.")
            return sorted(section) if isinstance(section, dict) else []
        self.logger.debug("Listing the packs of %s.", self.folder)
        return sorted(path.stem for path in self.folder.glob(f"*{self.SUFFIX}"))

    def read(self, name: str) -> WorkflowPack:
        """Read and check one pack.

        Args:
            name (str): The name of the pack.

        Returns:
            WorkflowPack: The checked pack.

        Raises:
            SEWorkflowPackMissing: If there is no such file or entry.
            SEWorkflowPackUnreadable: If the file cannot be read, is not UTF-8 or is not YAML.
            SEWorkflowPackStepKindUnknown: If a step names a kind the engine does not know.
            SEWorkflowPackInvalid: If the data does not validate or names another pack.
            SEWorkflowPackEngineExcluded: If the pack does not run on this engine.
        """
        path = self.path(name)
        data = self._section(name) if self.folder is None else self._load(name, path)
        self._check_kinds(data)
        pack = self._validate(name, path, data)
        self._check_engine(pack)
        self.logger.info("Read the workflow pack %s from %s.", name, path)
        return pack
