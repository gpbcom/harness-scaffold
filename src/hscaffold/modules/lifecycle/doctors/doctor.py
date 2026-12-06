from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Tuple

# First-party imports
from hscaffold.config.exceptions import SEHarnessFileError, SEHarnessFileMissing
from hscaffold.config.harness_config_file import HarnessConfigFile
from hscaffold.exceptions.enums import ExitCode
from hscaffold.managed.drift.drift_check import DriftCheck
from hscaffold.managed.drift.drift_report_printer import DriftReportPrinter
from hscaffold.managed.exceptions import SEManifestFileError
from hscaffold.managed.manifests.manifest_file import ManifestFile
from hscaffold.managed.overrides.override_folder import OverrideFolder
from hscaffold.models.config.ai_tools.enums import AiToolScope
from hscaffold.models.config.harness_config.exceptions import SEInvalidHarnessConfigException
from hscaffold.models.config.harness_config.harness_config import HarnessConfig
from hscaffold.models.lifecycle.doctors.checks.doctor_check import DoctorCheck
from hscaffold.models.lifecycle.doctors.checks.enums import CheckSection, CheckStatus
from hscaffold.models.lifecycle.doctors.diagnostics.doctor_diagnostic import Diagnostic
from hscaffold.models.lifecycle.roots.roots import ScopeRoots
from hscaffold.models.managed.manifests.manifest import Manifest
from hscaffold.modules.lifecycle.doctors.doctor_diagnostic_printer import DiagnosticPrinter
from hscaffold.modules.lifecycle.toolsets.toolset import Toolset
from hscaffold.registry.exceptions.registry_errors import SERegistryError
from hscaffold.terminal.consoles.console import TerminalConsole


class Doctor:
    """Diagnoses an installation: manifests, adapters, overrides and drift, and writes nothing.

    Attributes:
        COMMAND (ClassVar[str]): The name of the command.
        CONFIG_FILE (ClassVar[str]): The configuration file, in the project root.
        SECTIONS (ClassVar[Dict[AiToolScope, CheckSection]]): The report section of each scope.
        roots (ScopeRoots): The root folder of each scope.
        engine_version (str): The version of the running engine.
        scope (Optional[AiToolScope]): The only scope to examine, or ``None`` for both.
        drift_only (bool): Whether only the manifests and the drift are checked.
        toolset (Toolset): The adapters of the configuration.
        console (TerminalConsole): The console the report is printed through.
        logger (Logger): Logger instance.

    Notes:
        - **No file content and no credential is logged.**
    """

    COMMAND: ClassVar[str] = "doctor"
    CONFIG_FILE: ClassVar[str] = "harness.yaml"
    SECTIONS: ClassVar[Dict[AiToolScope, CheckSection]] = {
        AiToolScope.PROJECT: CheckSection.PROJECT_SCOPE,
        AiToolScope.GLOBAL: CheckSection.GLOBAL_SCOPE,
    }

    def __init__(
        self,
        roots: ScopeRoots,
        engine_version: str,
        scope: Optional[AiToolScope] = None,
        drift_only: bool = False,
        toolset: Optional[Toolset] = None,
        console: Optional[TerminalConsole] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the doctor.

        Args:
            roots (ScopeRoots): The root folder of each scope.
            engine_version (str): The version of the running engine.
            scope (Optional[AiToolScope]): The only scope to examine, or ``None`` for both.
            drift_only (bool): Whether to check only the manifests and the drift.
            toolset (Optional[Toolset]): The adapters, a new toolset when ``None``.
            console (Optional[TerminalConsole]): The console to print through, a new one when ``None``.
            logger (Optional[Logger]): Logger to use, a module logger when ``None``.
        """
        self.roots = roots
        self.engine_version = engine_version
        self.scope = scope
        self.drift_only = drift_only
        self.toolset = toolset if toolset else Toolset()
        self.console = console if console else TerminalConsole()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _load_config(self) -> Tuple[Optional[HarnessConfig], Optional[str], Optional[str]]:
        """Load ``harness.yaml``.

        Returns:
            Tuple[Optional[HarnessConfig], Optional[str], Optional[str]]: The configuration, the usage error and the
                usage fix. A missing file gives three ``None``.
        """
        path = self.roots.project / self.CONFIG_FILE
        try:
            return HarnessConfigFile().load(path), None, None
        except SEHarnessFileMissing:
            self.logger.debug("No %s to read.", self.CONFIG_FILE)
            return None, None, None
        except (SEHarnessFileError, SEInvalidHarnessConfigException) as error:
            self.logger.warning("The %s cannot be used: %s.", self.CONFIG_FILE, type(error).__name__)
            return None, error.cause, error.action

    def _tool_checks(self, config: HarnessConfig, scope: AiToolScope, manifest: Manifest) -> List[DoctorCheck]:
        """Check the adapters of one scope.

        Args:
            config (HarnessConfig): The configuration.
            scope (AiToolScope): The scope.
            manifest (Manifest): The manifest of the scope.

        Returns:
            List[DoctorCheck]: The lines of the adapters.
        """
        section = self.SECTIONS[scope]
        try:
            adapters = self.toolset.adapters(config, scope, self.scope)
        except SERegistryError as error:
            self.logger.warning("The adapters of the %s scope cannot be loaded: %s.", scope.value, type(error).__name__)
            subjects = ", ".join(entry.id.value for entry in config.ai_tools if entry.scope == scope)
            return [
                DoctorCheck(
                    section=section,
                    status=CheckStatus.FAIL,
                    subject=subjects or "ai-tools",
                    detail=error.cause,
                    fix=error.action,
                )
            ]
        checks: List[DoctorCheck] = []
        for adapter in adapters:
            availability = adapter.check_available()
            count = len([entry for entry in manifest.files if entry.tool == adapter.ID])
            if availability.installed:
                detail = f"installed {availability.version or 'version unknown'}, {count} managed files"
                checks.append(DoctorCheck(section=section, status=CheckStatus.OK, subject=adapter.ID, detail=detail))
            else:
                checks.append(
                    DoctorCheck(
                        section=section,
                        status=CheckStatus.WARN,
                        subject=adapter.ID,
                        detail="not installed on this machine",
                    )
                )
            for lack in adapter.lacks():
                checks.append(
                    DoctorCheck(section=section, status=CheckStatus.WARN, subject=adapter.ID, detail=lack.message)
                )
        return checks

    def _override_checks(self, scope: AiToolScope, manifest: Manifest) -> List[DoctorCheck]:
        """Check the overrides folder of one scope.

        Args:
            scope (AiToolScope): The scope.
            manifest (Manifest): The manifest of the scope.

        Returns:
            List[DoctorCheck]: One line for the applied overrides, then one failure per orphan.
        """
        section = self.SECTIONS[scope]
        folder = OverrideFolder(self.roots.of(scope))
        orphans = folder.orphans([entry.path for entry in manifest.files])
        applied = len(folder.targets()) - len(orphans)
        checks = [DoctorCheck(section=section, status=CheckStatus.OK, subject="overrides", detail=f"{applied} applied")]
        for target in orphans:
            self.logger.warning("An override of the %s scope has no managed file to apply to.", scope.value)
            checks.append(
                DoctorCheck(
                    section=section,
                    status=CheckStatus.FAIL,
                    subject=f"{OverrideFolder.DEFAULT_FOLDER}/{target}",
                    detail="orphan override",
                    fix="Remove it, or add the managed file it overrides, then run hscaffold upgrade.",
                )
            )
        return checks

    def _drift_checks(self, root: Path, manifest: Manifest) -> List[DoctorCheck]:
        """Run the drift check of one scope.

        Args:
            root (Path): The root of the scope.
            manifest (Manifest): The manifest of the scope.

        Returns:
            List[DoctorCheck]: One failure per finding.
        """
        report = DriftCheck(root, {entry.path: entry.hash for entry in manifest.files}).check()
        checks = [
            DoctorCheck(
                section=CheckSection.DRIFT,
                status=CheckStatus.FAIL,
                subject=finding.path,
                detail=DriftReportPrinter.REASONS[finding.state],
                fix=DriftReportPrinter.FIXES[finding.state],
            )
            for finding in report.findings
        ]
        self.logger.debug("Found %d drifted files.", len(checks))
        return checks

    def _common_checks(self, manifests: Dict[AiToolScope, Manifest]) -> List[DoctorCheck]:
        """List the files that both scopes manage.

        Args:
            manifests (Dict[AiToolScope, Manifest]): The installed manifests by scope.

        Returns:
            List[DoctorCheck]: One information line per file in both.
        """
        project = [entry.path for entry in manifests[AiToolScope.PROJECT].files]
        other = {entry.path for entry in manifests[AiToolScope.GLOBAL].files}
        common = [path for path in project if path in other]
        self.logger.debug("Found %d files in both scopes.", len(common))
        return [
            DoctorCheck(
                section=CheckSection.BOTH_SCOPES,
                status=CheckStatus.INFO,
                subject=path,
                detail="the project file wins",
            )
            for path in common
        ]

    ############################
    # Publicly Exposed Methods #
    ############################

    def diagnose(self) -> Diagnostic:
        """Examine the installation and build the diagnostic.

        Returns:
            Diagnostic: The facts of the run. Nothing is written.
        """
        scopes = [self.scope] if self.scope else [AiToolScope.PROJECT, AiToolScope.GLOBAL]
        config, usage_error, usage_fix = self._load_config()
        checks: List[DoctorCheck] = []
        manifests: Dict[str, str] = {}
        installed: Dict[AiToolScope, Manifest] = {}
        unreadable = False
        location = f"{ManifestFile.FOLDER_NAME}/{ManifestFile.FILE_NAME}"
        for scope in scopes:
            try:
                manifest = ManifestFile().read(self.roots.of(scope))
            except SEManifestFileError as error:
                self.logger.warning("The %s manifest is unreadable: %s.", scope.value, type(error).__name__)
                unreadable = True
                checks.append(
                    DoctorCheck(
                        section=self.SECTIONS[scope],
                        status=CheckStatus.FAIL,
                        subject=location,
                        detail="unreadable",
                        fix="Fix or remove the manifest, then run hscaffold upgrade.",
                    )
                )
                continue
            if manifest is None:
                self.logger.debug("The %s scope is not installed.", scope.value)
                continue
            installed[scope] = manifest
            manifests[scope.value] = location
        if not installed and not unreadable and usage_error is None:
            names = " or ".join(scope.value for scope in scopes)
            usage_error = f"Nothing is installed in the {names} scope."
            usage_fix = "Run: hscaffold upgrade"
        if not self.drift_only:
            for scope, manifest in installed.items():
                if config is not None:
                    checks.extend(self._tool_checks(config, scope, manifest))
                checks.extend(self._override_checks(scope, manifest))
        for scope, manifest in installed.items():
            checks.extend(self._drift_checks(self.roots.of(scope), manifest))
        if not self.drift_only and len(installed) == 2:
            checks.extend(self._common_checks(installed))
        self.logger.info("Diagnosed %d scopes with %d checks.", len(installed), len(checks))
        return Diagnostic(
            engine_version=self.engine_version,
            manifests=manifests,
            checks=checks,
            usage_error=usage_error,
            usage_fix=usage_fix,
        )

    def doctor(self) -> ExitCode:
        """Diagnose the installation and print the report.

        Returns:
            ExitCode: The exit code of the diagnostic.
        """
        diagnostic = self.diagnose()
        DiagnosticPrinter(self.console).write_report(diagnostic)
        self.logger.info("Doctor ended with exit code %d.", int(diagnostic.exit_code))
        return diagnostic.exit_code
