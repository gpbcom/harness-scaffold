from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Tuple

# First-party imports
from hscaffold.core.config.exception import SEHarnessFileError, SEHarnessFileMissing
from hscaffold.core.config.file import HarnessConfigFile
from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.engine.managed.drift.drift import DriftCheck
from hscaffold.engine.managed.drift.report import DriftReportPrinter
from hscaffold.engine.managed.exception import SEManifestFileError
from hscaffold.engine.managed.file.manifest.manifest import ManifestFile
from hscaffold.engine.managed.override.override import OverrideFolder
from hscaffold.extension.adapter.lookup.lookup import HostResolver
from hscaffold.extension.adapter.lookup.toolset.toolset import Toolset
from hscaffold.extension.registry.exception.registry_errors import SERegistryError
from hscaffold.model.core.config.ai.tool.enums import AiToolScope
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.core.config.harness.config.exception import SEInvalidHarnessConfigException
from hscaffold.model.engine.managed.manifest.manifest import Manifest
from hscaffold.model.extension.adapter.git.degradation.degradation import Degradation
from hscaffold.model.extension.adapter.git.exception import SEGitHostError, SEGitHostUnauthorizedError
from hscaffold.model.module.lifecycle.doctor.check.check import DoctorCheck
from hscaffold.model.module.lifecycle.doctor.check.enums import CheckSection, CheckStatus
from hscaffold.model.module.lifecycle.doctor.diagnostic.diagnostic import Diagnostic
from hscaffold.model.module.lifecycle.root.roots import ScopeRoots
from hscaffold.module.lifecycle.doctor.diagnostic import DiagnosticPrinter
from hscaffold.module.lifecycle.flow import LifecycleFlow


class Doctor(LifecycleFlow):
    """Diagnoses an installation: manifests, adapters, overrides and drift, and writes nothing.

    Attributes:
        COMMAND (ClassVar[str]): The name of the command.
        SECTIONS (ClassVar[Dict[AiToolScope, CheckSection]]): The report section of each scope.
        roots (ScopeRoots): The root folder of each scope.
        engine_version (str): The version of the running engine.
        scope (Optional[AiToolScope]): The only scope to examine, or ``None`` for both.
        drift_only (bool): Whether only the manifests and the drift are checked.
        toolset (Toolset): The adapters of the configuration.
        resolver (HostResolver): Finds the Git host adapter of the configuration.
        git_host (bool): Whether the Git host section is checked.
        console (TerminalConsole): The console the report is printed through.
        logger (Logger): Logger instance.

    Notes:
        - **No file content and no credential is logged.**
    """

    COMMAND: ClassVar[str] = "doctor"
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
        resolver: Optional[HostResolver] = None,
        git_host: bool = True,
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
            resolver (Optional[HostResolver]): Finds the Git host adapter, a new resolver when ``None``.
            git_host (bool): Whether to check the Git host credential, ``False`` for the setup verification.
            logger (Optional[Logger]): Logger to use, a module logger when ``None``.
        """
        super().__init__(roots, scope, console)
        self.logger = logger if logger else getLogger(__name__)
        self.engine_version = engine_version
        self.drift_only = drift_only
        self.toolset = toolset if toolset else Toolset()
        self.resolver = resolver if resolver else HostResolver()
        self.git_host = git_host

    ############################
    # Internal Helpers Methods #
    ############################

    def _diagnose_config(self) -> Tuple[Optional[HarnessConfig], Optional[str], Optional[str]]:
        """Load ``harness.yaml`` without raising, as the doctor reports a bad file instead.

        Returns:
            Tuple[Optional[HarnessConfig], Optional[str], Optional[str]]: The configuration, the usage error and the
                usage fix. A missing file gives three ``None``.
        """
        try:
            return HarnessConfigFile().load(self._config_path()), None, None
        except SEHarnessFileMissing:
            self.logger.debug("No %s to read.", self.CONFIG_FILE)
            return None, None, None
        except (SEHarnessFileError, SEInvalidHarnessConfigException) as error:
            self.logger.warning("The %s cannot be used: %s.", self.CONFIG_FILE, type(error).__name__)
            return None, error.cause, error.action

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

    def _git_host_checks(self, config: HarnessConfig) -> List[DoctorCheck]:
        """Check the credential of the Git host and its scopes, through the adapter only.

        Args:
            config (HarnessConfig): The configuration.

        Returns:
            List[DoctorCheck]: The lines of the Git host section, with no credential value in them.
        """
        section = CheckSection.GIT_HOST
        host = config.git.host.value
        try:
            adapter = self.resolver.adapter(config)
        except SERegistryError as error:
            self.logger.warning("The Git host %s cannot be loaded: %s.", host, type(error).__name__)
            return [
                DoctorCheck(
                    section=section, status=CheckStatus.WARN, subject=host, detail=error.cause, fix=error.action
                )
            ]
        try:
            access = adapter.check_access()
        except SEGitHostUnauthorizedError as error:
            self.logger.warning("The Git host %s refused the credential: %s.", host, type(error).__name__)
            return [
                DoctorCheck(
                    section=section, status=CheckStatus.FAIL, subject=host, detail=error.cause, fix=error.action
                )
            ]
        except SEGitHostError as error:
            self.logger.warning("The Git host %s cannot be read: %s.", host, type(error).__name__)
            return [
                DoctorCheck(
                    section=section,
                    status=CheckStatus.INFO,
                    subject=host,
                    detail=f"not read: {error.cause}",
                    fix=error.action,
                )
            ]
        if isinstance(access, Degradation):
            self.logger.info("The scopes of the Git host %s are not read.", host)
            return [
                DoctorCheck(
                    section=section,
                    status=CheckStatus.INFO,
                    subject=host,
                    detail=f"not read: {access.reason} {access.instead}",
                )
            ]
        if not access.scopes and access.needed_scopes:
            self.logger.info("The host %s reports no scopes, as a fine-grained token does.", host)
            return [
                DoctorCheck(
                    section=section,
                    status=CheckStatus.INFO,
                    subject=host,
                    detail=f"not read: the token reports no scopes, give it {', '.join(access.needed_scopes)}",
                )
            ]
        checks: List[DoctorCheck] = []
        missing = access.missing_scopes
        excess = [scope for scope in access.scopes if scope not in access.needed_scopes]
        if missing:
            self.logger.warning("The credential of the Git host %s lacks %d scopes.", host, len(missing))
            checks.append(
                DoctorCheck(
                    section=section,
                    status=CheckStatus.WARN,
                    subject=host,
                    detail=f"missing scopes: {', '.join(missing)}",
                    fix="Run: hscaffold credentials set",
                )
            )
        else:
            checks.append(
                DoctorCheck(
                    section=section,
                    status=CheckStatus.OK,
                    subject=host,
                    detail=f"account {access.account.login}, every needed scope held",
                )
            )
        if excess:
            self.logger.debug("The credential of the Git host %s holds %d more scopes than needed.", host, len(excess))
            checks.append(
                DoctorCheck(
                    section=section,
                    status=CheckStatus.INFO,
                    subject=host,
                    detail=f"scopes in excess: {', '.join(excess)}",
                )
            )
        return checks

    async def _tool_checks(self, config: HarnessConfig, scope: AiToolScope, manifest: Manifest) -> List[DoctorCheck]:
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
            availability = await adapter.check_available()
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

    ############################
    # Publicly Exposed Methods #
    ############################

    async def diagnose(self) -> Diagnostic:
        """Examine the installation and build the diagnostic.

        Returns:
            Diagnostic: The facts of the run. Nothing is written.
        """
        scopes = [self.scope] if self.scope else list(self.SCOPES)
        config, usage_error, usage_fix = self._diagnose_config()
        checks: List[DoctorCheck] = []
        manifests: Dict[str, str] = {}
        installed: Dict[AiToolScope, Manifest] = {}
        unreadable = False
        location = self._manifest_location()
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
                    checks.extend(await self._tool_checks(config, scope, manifest))
                checks.extend(self._override_checks(scope, manifest))
        if self.git_host and not self.drift_only and config is not None:
            checks.extend(self._git_host_checks(config))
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

    async def doctor(self) -> ExitCode:
        """Diagnose the installation and print the report.

        Returns:
            ExitCode: The exit code of the diagnostic.
        """
        diagnostic = await self.diagnose()
        DiagnosticPrinter(self.console).display(diagnostic)
        self.logger.info("Doctor ended with exit code %d.", int(diagnostic.exit_code))
        return diagnostic.exit_code
