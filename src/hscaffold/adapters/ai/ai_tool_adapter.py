from __future__ import annotations

# Standard library imports
import shutil
import subprocess
from abc import ABC, abstractmethod
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, FrozenSet, List, Optional, Tuple

# First-party imports
from hscaffold.models.agent_runs.enums import AgentTier
from hscaffold.models.agent_runs.outputs.output import AgentOutput
from hscaffold.models.agent_runs.requests.request import AgentRequest
from hscaffold.models.ai_adapters.availabilities.availability import ToolAvailability
from hscaffold.models.ai_adapters.descriptions.description import AdapterDescription
from hscaffold.models.ai_adapters.enums import AdapterCapability, FileKind
from hscaffold.models.ai_adapters.exceptions import (
    SEAdapterHeadlessUnavailable,
    SEAdapterKindUnsupported,
    SEAdapterScopeUnsupported,
    SEAdapterTierUnknown,
)
from hscaffold.models.ai_adapters.file_specs.file_spec import FileSpec
from hscaffold.models.ai_adapters.headless_commands.headless_command import HeadlessCommand
from hscaffold.models.ai_adapters.lacks.lack import Lack
from hscaffold.models.ai_adapters.scope_specs.scope_spec import ScopeSpec
from hscaffold.models.config.ai_tools.enums import AiToolScope
from hscaffold.models.config.harness_config.harness_config import HarnessConfig


class AiToolAdapter(ABC):
    """Interface of an AI coding tool adapter (I-T05-01), with the logic every adapter shares.

    Attributes:
        INTERFACE_VERSION (ClassVar[str]): The interface version the adapter speaks.
        TIERS_KEY (ClassVar[str]): The configuration key that maps the tiers to models.
        ID (ClassVar[str]): The kebab-case id of the adapter, set by each adapter.
        DISPLAY_NAME (ClassVar[str]): The name shown to people, set by each adapter.
        EXECUTABLE (ClassVar[str]): The executable name looked up on ``PATH``, set by each adapter.
        CAPABILITIES (ClassVar[FrozenSet[AdapterCapability]]): The capabilities the adapter implements.
        TIER_MODELS (ClassVar[Dict[AgentTier, str]]): The model of each tier, set by each adapter.
        FORBIDDEN_ACTIONS (ClassVar[Tuple[str, ...]]): The actions an agent never takes, set by each adapter.
        VERSION_OPTION (ClassVar[str]): The option that prints the version.
        VERSION_TIMEOUT_S (ClassVar[int]): The time allowed to read the version, in seconds.
        executable (str): The executable name or path in use.
        logger (Logger): Logger of the adapter.

    Notes:
        - **The adapter never writes a file and opens none**: it only says what to write and where.
    """

    INTERFACE_VERSION: ClassVar[str] = "1"
    TIERS_KEY: ClassVar[str] = "ai-tools[].tiers"
    ID: ClassVar[str]
    DISPLAY_NAME: ClassVar[str]
    EXECUTABLE: ClassVar[str]
    CAPABILITIES: ClassVar[FrozenSet[AdapterCapability]]
    TIER_MODELS: ClassVar[Dict[AgentTier, str]]
    FORBIDDEN_ACTIONS: ClassVar[Tuple[str, ...]]
    VERSION_OPTION: ClassVar[str] = "--version"
    VERSION_TIMEOUT_S: ClassVar[int] = 30

    def __init__(self, executable: Optional[str] = None, logger: Optional[Logger] = None) -> None:
        """Create the adapter.

        Args:
            executable (Optional[str]): A name or a path of the executable, the adapter's default when ``None``.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        self.executable: str = executable if executable else self.EXECUTABLE
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _resolve_executable(self) -> Optional[str]:
        """Find the executable on ``PATH``.

        Returns:
            Optional[str]: The full path, or ``None`` when the executable is missing.
        """
        return shutil.which(self.executable)

    @abstractmethod
    def _target_path(self, kind: FileKind, name: str, scope: ScopeSpec) -> str:
        """Give the path of one file of the tool, relative to the root of the scope.

        Args:
            kind (FileKind): The kind of file.
            name (str): The name of the file.
            scope (ScopeSpec): The scope the file is for.

        Returns:
            str: The relative path.
        """

    @abstractmethod
    def _files(self, config: HarnessConfig, scope: ScopeSpec) -> List[FileSpec]:
        """List the files to generate for the tool.

        Args:
            config (HarnessConfig): The configuration of the harness.
            scope (ScopeSpec): The scope to generate for.

        Returns:
            List[FileSpec]: The files, in order.
        """

    def _tier_models(self) -> Dict[AgentTier, str]:
        """Map each tier the tool knows to its model.

        Returns:
            Dict[AgentTier, str]: A copy of the tier models.
        """
        return dict(self.TIER_MODELS)

    def _version(self, executable: str) -> Optional[str]:
        """Read the version of the tool.

        Args:
            executable (str): The resolved executable.

        Returns:
            Optional[str]: The first non-empty line of the output, or None when it fails or is empty.
        """
        self.logger.debug("Reading the version of %s.", self.DISPLAY_NAME)
        done = subprocess.run(
            [executable, self.VERSION_OPTION],
            capture_output=True,
            text=True,
            encoding="utf-8",
            timeout=self.VERSION_TIMEOUT_S,
            check=False,
        )
        if done.returncode != 0:
            self.logger.warning("%s exited with code %d when asked its version.", self.DISPLAY_NAME, done.returncode)
            return None
        for text in (done.stdout, done.stderr):
            for line in text.splitlines():
                if line.strip():
                    return line.strip()
        self.logger.warning("%s gave no version.", self.DISPLAY_NAME)
        return None

    @abstractmethod
    def _headless_command(self, executable: str, request: AgentRequest, model: str) -> HeadlessCommand:
        """Build the headless command that runs one request.

        Args:
            executable (str): The full path of the executable.
            request (AgentRequest): The request to run.
            model (str): The model of the request's tier.

        Returns:
            HeadlessCommand: The command to run.
        """

    ############################
    # Publicly Exposed Methods #
    ############################

    def describe(self) -> AdapterDescription:
        """Describe the adapter.

        Returns:
            AdapterDescription: Its id, name, scopes and capabilities, the capabilities sorted by value.
        """
        return AdapterDescription(
            id=self.ID,
            name=self.DISPLAY_NAME,
            scopes=[spec.name for spec in self.scopes()],
            capabilities=sorted(self.CAPABILITIES, key=lambda capability: capability.value),
        )

    @abstractmethod
    def scopes(self) -> List[ScopeSpec]:
        """List the scopes the tool supports.

        Returns:
            List[ScopeSpec]: One spec per supported scope.
        """

    def scope(self, name: AiToolScope) -> ScopeSpec:
        """Give the declared spec of one scope.

        Args:
            name (AiToolScope): The scope asked for.

        Returns:
            ScopeSpec: The spec of that scope.

        Raises:
            SEAdapterScopeUnsupported: When the adapter does not declare the scope.
        """
        specs = self.scopes()
        for spec in specs:
            if spec.name == name:
                self.logger.debug("Scope %s of %s resolved.", name.value, self.ID)
                return spec
        supported = ", ".join(spec.name.value for spec in specs)
        self.logger.error("Scope %s is not supported by %s.", name.value, self.ID)
        raise SEAdapterScopeUnsupported(
            self.ID,
            f"The {self.DISPLAY_NAME} adapter does not support the {name.value} scope.",
            f"Use one of its supported scopes: {supported}.",
        )

    def target_path(self, kind: FileKind, name: str, scope: AiToolScope) -> str:
        """Give the path of one file, relative to the root of its scope.

        Args:
            kind (FileKind): The kind of file.
            name (str): The name of the file.
            scope (AiToolScope): The scope the file is for.

        Returns:
            str: The relative path, with ``/`` separators.

        Raises:
            SEAdapterKindUnsupported: When the scope does not hold that kind.
        """
        spec = self.scope(scope)
        if kind not in spec.kinds:
            self.logger.error("Kind %s is not supported by %s at %s.", kind.value, self.ID, scope.value)
            raise SEAdapterKindUnsupported(
                self.ID,
                f"The {self.DISPLAY_NAME} adapter does not write the {kind.value} kind at the {scope.value} scope.",
                "Choose a kind of the scope or another scope.",
            )
        path = self._target_path(kind, name, spec).replace("\\", "/")
        self.logger.debug("Target path of %s %s is %s.", kind.value, name, path)
        return path

    def files(self, config: HarnessConfig, scope: AiToolScope) -> List[FileSpec]:
        """List the files to generate at one scope, without writing any.

        Args:
            config (HarnessConfig): The configuration of the harness.
            scope (AiToolScope): The scope to generate for.

        Returns:
            List[FileSpec]: The files to generate.

        Raises:
            SEAdapterKindUnsupported: When a file has a kind the scope lacks, or belongs to one repository at
                the global scope.
        """
        spec = self.scope(scope)
        specs = self._files(config, spec)
        for file_spec in specs:
            outside = file_spec.kind not in spec.kinds
            repository_only = file_spec.repository_only and scope == AiToolScope.GLOBAL
            if outside or repository_only:
                self.logger.error("File kind %s refused by %s at %s.", file_spec.kind.value, self.ID, scope.value)
                raise SEAdapterKindUnsupported(
                    self.ID,
                    f"The {file_spec.kind.value} kind cannot be written at the {scope.value} scope "  # noqa: E501
                    f"of the {self.DISPLAY_NAME} adapter.",
                    "Keep what belongs to one repository at the project scope.",
                )
        self.logger.debug("%d files for %s at %s.", len(specs), self.ID, scope.value)
        return specs

    def tool_folders(self, scope: AiToolScope) -> List[str]:
        """List the folders the tool owns entirely, whose every file must be managed or an exception.

        Args:
            scope (AiToolScope): The scope asked for.

        Returns:
            List[str]: The folders, relative to the scope root with ``/``, none in the base class.

        Raises:
            SEAdapterScopeUnsupported: When the adapter does not declare the scope.
        """
        self.scope(scope)
        self.logger.debug("No tool folder for %s at %s.", self.ID, scope.value)
        return []

    def folder_exceptions(self, scope: AiToolScope) -> List[str]:
        """List the paths the engine never writes and that ``.gitignore`` lists at project scope.

        Args:
            scope (AiToolScope): The scope asked for.

        Returns:
            List[str]: The paths relative to the scope root, a trailing ``/`` marking a whole folder, none in
                the base class.

        Raises:
            SEAdapterScopeUnsupported: When the adapter does not declare the scope.
        """
        self.scope(scope)
        self.logger.debug("No folder exception for %s at %s.", self.ID, scope.value)
        return []

    def key_managed_paths(self, scope: AiToolScope) -> List[str]:
        """List the JSON settings files whose harness part is merged key by key with the team's keys.

        Args:
            scope (AiToolScope): The scope asked for.

        Returns:
            List[str]: The paths, among those of ``files``, none in the base class.

        Raises:
            SEAdapterScopeUnsupported: When the adapter does not declare the scope.
        """
        self.scope(scope)
        self.logger.debug("No key-managed path for %s at %s.", self.ID, scope.value)
        return []

    @abstractmethod
    def instruction_files(self, root: Path) -> List[Path]:
        """List the instruction and agent files the tool already holds, read-only.

        Args:
            root (Path): The folder to look in.

        Returns:
            List[Path]: The files found.
        """

    @abstractmethod
    def lacks(self) -> List[Lack]:
        """List what the tool lacks and what replaces it.

        Returns:
            List[Lack]: One lack per missing capability.
        """

    def capability_gaps(self) -> List[AdapterCapability]:
        """List the capabilities that are neither implemented nor replaced.

        Returns:
            List[AdapterCapability]: The gaps, sorted by value.
        """
        replaced = {lack.capability for lack in self.lacks()}
        gaps = sorted(
            (capability for capability in AdapterCapability if capability not in self.CAPABILITIES | replaced),
            key=lambda capability: capability.value,
        )
        for gap in gaps:
            self.logger.warning("The %s adapter has a gap in %s.", self.ID, gap.value)
        return gaps

    def check_available(self) -> ToolAvailability:
        """Check that the tool is installed.

        Returns:
            ToolAvailability: Whether it is installed, its version when readable and its headless mode.
        """
        path = self._resolve_executable()
        if path is None:
            self.logger.warning("The executable %s of %s was not found.", self.executable, self.ID)
            return ToolAvailability(installed=False)
        version: Optional[str]
        try:
            version = self._version(path)
        except (OSError, subprocess.SubprocessError) as error:
            self.logger.warning("The version of %s cannot be read: %s.", self.ID, type(error).__name__)
            version = None
        return ToolAvailability(
            installed=True,
            version=version,
            headless=AdapterCapability.HEADLESS in self.CAPABILITIES,
        )

    def model_for_tier(self, tier: AgentTier) -> str:
        """Give the model of one tier.

        Args:
            tier (AgentTier): The tier asked for.

        Returns:
            str: The model.

        Raises:
            SEAdapterTierUnknown: When the tool has no model for the tier.
        """
        models = self._tier_models()
        if tier not in models:
            self.logger.error("Tier %s is unknown to %s.", tier.value, self.ID)
            raise SEAdapterTierUnknown(
                self.ID,
                f"The {self.DISPLAY_NAME} adapter has no model for the {tier.value} tier.",
                f"Set the tier under {self.TIERS_KEY}.",
            )
        return models[tier]

    def headless_command(self, request: AgentRequest) -> HeadlessCommand:
        """Build the headless command of one request.

        Args:
            request (AgentRequest): The request to run.

        Returns:
            HeadlessCommand: The command to run.

        Raises:
            SEAdapterHeadlessUnavailable: When the tool has no headless mode or is not installed.
        """
        if AdapterCapability.HEADLESS not in self.CAPABILITIES:
            self.logger.error("%s has no headless mode.", self.ID)
            raise SEAdapterHeadlessUnavailable(
                self.ID,
                f"The {self.DISPLAY_NAME} adapter has no headless mode.",
                "Use another tool for this work, or see the lack of the adapter.",
            )
        path = self._resolve_executable()
        if path is None:
            self.logger.error("The executable %s of %s was not found.", self.executable, self.ID)
            raise SEAdapterHeadlessUnavailable(
                self.ID,
                f"The {self.DISPLAY_NAME} executable {self.executable} was not found.",
                f"Install {self.DISPLAY_NAME} and sign in.",
            )
        return self._headless_command(path, request, self.model_for_tier(request.tier))

    @abstractmethod
    def read_output(self, stdout: str, stderr: str, exit_code: int) -> AgentOutput:
        """Read the output of a headless run.

        Args:
            stdout (str): The standard output of the tool.
            stderr (str): The standard error of the tool.
            exit_code (int): The exit code of the tool.

        Returns:
            AgentOutput: The text, result and tokens.

        Raises:
            SEAdapterOutputUnreadable: When the output holds no result in the form asked.
        """

    def forbidden_actions(self) -> List[str]:
        """List the generic actions the generated permissions and guard refuse.

        Returns:
            List[str]: A copy of the forbidden actions.
        """
        return list(self.FORBIDDEN_ACTIONS)
