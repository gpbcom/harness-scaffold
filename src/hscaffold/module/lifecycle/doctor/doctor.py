from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Tuple

# First-party imports
from hscaffold.core.config.company.exception import SECompanyLevelError
from hscaffold.core.config.exception import SEHarnessFileError, SEHarnessFileMissing
from hscaffold.core.config.file import HarnessConfigFile
from hscaffold.core.config.people.settings.settings import PersonalSettingsFile
from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.theme.enums import LineKind
from hscaffold.engine.managed.drift.drift import DriftCheck
from hscaffold.engine.managed.drift.folder.folder import ToolFolder
from hscaffold.engine.managed.drift.owned.owned import OwnedFileReview
from hscaffold.engine.managed.exception import SEManifestFileError
from hscaffold.engine.managed.file.manifest.manifest import ManifestFile
from hscaffold.engine.managed.generation.scan.mcp.exception import SEMcpServerFileUnparsable
from hscaffold.engine.managed.generation.scan.mcp.mcp import McpServerCheck
from hscaffold.engine.managed.override.override import OverrideFolder
from hscaffold.extension.adapter.ai.claude.sandbox.sandbox import ClaudeCodeSandbox
from hscaffold.extension.adapter.ai.common.md import AgentsMdAdapter
from hscaffold.extension.adapter.lookup.lookup import AdapterLookup
from hscaffold.extension.registry.exception.registry_errors import SERegistryError
from hscaffold.model.core.config.ai.tool.enums import AiToolScope
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.core.config.harness.config.exception import SEInvalidHarnessConfigException
from hscaffold.model.engine.managed.manifest.manifest import Manifest
from hscaffold.model.engine.managed.safety.mcp.enums import McpFindingKind
from hscaffold.model.extension.adapter.ai.exception import SEAdapterScopeUnsupported
from hscaffold.model.extension.adapter.git.degradation.degradation import Degradation
from hscaffold.model.extension.adapter.git.exception import SEGitHostError, SEGitHostUnauthorizedError
from hscaffold.model.extension.pack.exception import SELanguagePackError
from hscaffold.model.module.lifecycle.doctor.check.check import DoctorCheck
from hscaffold.model.module.lifecycle.doctor.check.enums import CheckSection, CheckStatus
from hscaffold.model.module.lifecycle.doctor.diagnostic.diagnostic import Diagnostic
from hscaffold.model.module.lifecycle.doctor.diagnostic.manifest.manifest import DiagnosticManifests
from hscaffold.model.module.lifecycle.root.roots import ScopeRoots
from hscaffold.module.lifecycle.doctor.capture.capture import CaptureCheck
from hscaffold.module.lifecycle.doctor.company.company import CompanyVersionCheck
from hscaffold.module.lifecycle.doctor.length.length import InstructionLength
from hscaffold.module.lifecycle.doctor.sandbox.sandbox import SandboxCheck
from hscaffold.module.lifecycle.doctor.team.team import TeamCheck
from hscaffold.module.lifecycle.doctor.withdrawal.withdrawal import PackWithdrawalCheck
from hscaffold.module.lifecycle.flow import LifecycleFlow
from hscaffold.module.mcp.library.library import McpLibrary
from hscaffold.module.setup.generation.pack.exception import SEPackSetPackInvalid
from hscaffold.module.setup.generation.pack.set import PackSet
from hscaffold.module.spec.capture.driver.driver import CaptureDriver


class Doctor(LifecycleFlow):
    """Diagnoses an installation, its manifests, adapters, overrides and drift, and prints the report of S-F3-02.

    Attributes:
        COMMAND (ClassVar[str]): The name of the command.
        SECTIONS (ClassVar[Dict[AiToolScope, CheckSection]]): The report section of each scope.
        SECTION_SCOPES (ClassVar[Dict[CheckSection, AiToolScope]]): The scope each scope section stands for.
        SECTION_TITLES (ClassVar[Dict[CheckSection, str]]): The title of each section, as the report writes it.
        STATUS_WORDS (ClassVar[Dict[CheckStatus, str]]): The word written for each status.
        STATUS_LINES (ClassVar[Dict[CheckStatus, LineKind]]): The line kind written for each status.
        HEALTHY (ClassVar[str]): The last line of a report with no problem and no warning.
        REVIEW_FIX (ClassVar[str]): What to do about a finding of a changed team-owned file.
        SERVER_FIXES (ClassVar[Dict[McpFindingKind, str]]): What to do about each kind of MCP server finding.
        roots (ScopeRoots): The root folder of each scope.
        engine_version (str): The version of the running engine.
        scope (Optional[AiToolScope]): The only scope to examine, or ``None`` for both.
        drift_only (bool): Whether only the manifests and the drift are checked.
        lookup (AdapterLookup): The adapters of the configuration.
        packs (PackSet): The language packs of the configuration.
        git_host (bool): Whether the Git host section is checked.
        library (McpLibrary): The probe of the optional MCP library.
        mcp_check (McpServerCheck): The check of the team's MCP servers.
        console (TerminalConsole): The console the report is printed through.
        capture (Optional[CaptureDriver]): The capture drivers of the Capture section, a new lookup when ``None``.
        team_check (Optional[TeamCheck]): The Team check of the last diagnosis, ``None`` when it had none.
        installed (Dict[AiToolScope, Manifest]): The manifests the last diagnosis read, by installed scope.
        withdrawals (PackWithdrawalCheck): The check of the pinned packs that their index has withdrawn.
        company (CompanyVersionCheck): The check of a newer version of the company configuration.
        length (InstructionLength): The check of the instruction and rule files that are too long.
        sandbox (Optional[ClaudeCodeSandbox]): The sandbox of Claude Code the project section reports, a new one when
            ``None``.
        logger (Logger): Logger instance.

    Notes:
        - **``diagnose()`` writes nothing but the answers about MCP servers**, which ``McpServerCheck`` records when a
          person answers in a terminal. ``doctor()`` also writes ``team.me`` of the personal settings, once, for a
          verified person, and a manifest whose changed team-owned files were reviewed.
        - **The team's MCP files are only read.**
        - Everything printed goes through the console.
        - **No file content and no credential is logged.**
    """

    COMMAND: ClassVar[str] = "doctor"
    SECTIONS: ClassVar[Dict[AiToolScope, CheckSection]] = {
        AiToolScope.PROJECT: CheckSection.PROJECT_SCOPE,
        AiToolScope.GLOBAL: CheckSection.GLOBAL_SCOPE,
    }
    SECTION_SCOPES: ClassVar[Dict[CheckSection, AiToolScope]] = {
        CheckSection.PROJECT_SCOPE: AiToolScope.PROJECT,
        CheckSection.GLOBAL_SCOPE: AiToolScope.GLOBAL,
    }
    SECTION_TITLES: ClassVar[Dict[CheckSection, str]] = {
        CheckSection.PROJECT_SCOPE: "Project scope (.)",
        CheckSection.GLOBAL_SCOPE: "Global scope (~)",
        CheckSection.DRIFT: "Drift",
        CheckSection.BOTH_SCOPES: "Same file in both scopes",
        CheckSection.GIT_HOST: "Git host",
        CheckSection.TEAM: "Team",
        CheckSection.CAPTURE: "Capture",
    }
    STATUS_WORDS: ClassVar[Dict[CheckStatus, str]] = {
        CheckStatus.OK: "ok",
        CheckStatus.WARN: "warn",
        CheckStatus.FAIL: "FAIL",
        CheckStatus.INFO: "info",
    }
    STATUS_LINES: ClassVar[Dict[CheckStatus, LineKind]] = {
        CheckStatus.OK: LineKind.DONE,
        CheckStatus.WARN: LineKind.WARNING,
        CheckStatus.FAIL: LineKind.FAILED,
        CheckStatus.INFO: LineKind.INFORMATION,
    }
    HEALTHY: ClassVar[str] = "Result: healthy"
    REVIEW_FIX: ClassVar[str] = "Run hscaffold doctor or hscaffold upgrade in a terminal to answer it."
    SERVER_FIXES: ClassVar[Dict[McpFindingKind, str]] = {
        McpFindingKind.CREDENTIAL: "Replace the value with a reference to an environment variable.",
        McpFindingKind.EXTERNAL_CONTENT: "Keep the server only if you trust what it fetches.",
        McpFindingKind.NOT_HTTPS: "Use the https address of the server.",
        McpFindingKind.REMOTE_HOST: "Keep the server only if you trust the host of its address.",
        McpFindingKind.SCAN_PATTERN: "Check what the entry runs before you use the server.",
        McpFindingKind.UNPINNED_PACKAGE: "Pin the package to an exact version or an image digest.",
    }

    def __init__(
        self,
        roots: ScopeRoots,
        engine_version: str,
        scope: Optional[AiToolScope] = None,
        drift_only: bool = False,
        lookup: Optional[AdapterLookup] = None,
        console: Optional[TerminalConsole] = None,
        git_host: bool = True,
        packs: Optional[PackSet] = None,
        library: Optional[McpLibrary] = None,
        mcp_check: Optional[McpServerCheck] = None,
        capture: Optional[CaptureDriver] = None,
        withdrawals: Optional[PackWithdrawalCheck] = None,
        company: Optional[CompanyVersionCheck] = None,
        length: Optional[InstructionLength] = None,
        sandbox: Optional[ClaudeCodeSandbox] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the doctor.

        Args:
            roots (ScopeRoots): The root folder of each scope.
            engine_version (str): The version of the running engine.
            scope (Optional[AiToolScope]): The only scope to examine, or ``None`` for both.
            drift_only (bool): Whether to check only the manifests and the drift.
            lookup (Optional[AdapterLookup]): The adapters, a new lookup when ``None``.
            console (Optional[TerminalConsole]): The console to print through, a new one when ``None``.
            git_host (bool): Whether to check the Git host credential, ``False`` for the setup verification.
            packs (Optional[PackSet]): The language packs, a new set when ``None``.
            library (Optional[McpLibrary]): The probe of the MCP library, a new one when ``None``.
            mcp_check (Optional[McpServerCheck]): The check of the team's MCP servers, a new one on the doctor's console
                when ``None``.
            capture (Optional[CaptureDriver]): The capture drivers, a new lookup when ``None``.
            withdrawals (Optional[PackWithdrawalCheck]): The check of withdrawn packs, a new one on the project root
                when ``None``.
            company (Optional[CompanyVersionCheck]): The check of the company version, a new one on the project root
                when ``None``.
            length (Optional[InstructionLength]): The check of long instruction files, a new one when ``None``.
            sandbox (Optional[ClaudeCodeSandbox]): The sandbox of Claude Code, a new one when ``None``.
            logger (Optional[Logger]): Logger to use, a module logger when ``None``.
        """
        super().__init__(roots, scope, console)
        self.logger = logger if logger else getLogger(__name__)
        self.engine_version = engine_version
        self.drift_only = drift_only
        self.lookup = lookup if lookup else AdapterLookup()
        self.git_host = git_host
        self.packs = packs if packs else PackSet()
        self.library = library if library else McpLibrary()
        self.mcp_check = mcp_check if mcp_check else McpServerCheck(console=self.console)
        self.capture = capture
        self.withdrawals = withdrawals if withdrawals else PackWithdrawalCheck(roots.of(AiToolScope.PROJECT))
        self.company = company if company else CompanyVersionCheck(roots.of(AiToolScope.PROJECT))
        self.length = length if length else InstructionLength()
        self.sandbox = sandbox
        self.team_check: Optional[TeamCheck] = None
        self.installed: Dict[AiToolScope, Manifest] = {}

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
        except (SEHarnessFileError, SEInvalidHarnessConfigException, SECompanyLevelError) as error:
            self.logger.warning("The %s cannot be used: %s.", self.CONFIG_FILE, type(error).__name__)
            return None, error.cause, error.action

    def _override_checks(self, scope: AiToolScope, manifest: Manifest) -> List[DoctorCheck]:
        """Check the overrides folder of one scope.

        Args:
            scope (AiToolScope): The scope.
            manifest (Manifest): The manifest of the scope.

        Returns:
            List[DoctorCheck]: One line for the applied overrides, then one failure per orphan and one per override
                of a team-owned file.
        """
        section = self.SECTIONS[scope]
        folder = OverrideFolder(self.roots.of(scope), team_owned=[entry.path for entry in manifest.team_files])
        orphans = folder.orphans([entry.path for entry in manifest.engine_files])
        refused = folder.refused()
        applied = len(folder.targets()) - len(orphans) - len(refused)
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
        for target in refused:
            self.logger.warning("An override of the %s scope targets a team-owned file.", scope.value)
            checks.append(
                DoctorCheck(
                    section=section,
                    status=CheckStatus.FAIL,
                    subject=f"{OverrideFolder.DEFAULT_FOLDER}/{target}",
                    detail="override of a team-owned file",
                    fix=OverrideFolder.TEAM_OWNED_ACTION.format(path=target),
                )
            )
        return checks

    def _drift_checks(self, root: Path, manifest: Manifest) -> List[DoctorCheck]:
        """Run the drift check of one scope.

        Args:
            root (Path): The root of the scope.
            manifest (Manifest): The manifest of the scope.

        Returns:
            List[DoctorCheck]: One failure per finding, naming the changed key of a key-managed file.
        """
        expected = {entry.path: entry.hash for entry in manifest.engine_files}
        keys = {entry.path: entry.keys for entry in manifest.engine_files if entry.keys is not None}
        report = DriftCheck(root, expected, keys=keys).check()
        checks = [
            DoctorCheck(
                section=CheckSection.DRIFT,
                status=CheckStatus.FAIL,
                subject=finding.path,
                detail=(
                    DriftCheck.REASONS[finding.state]
                    if finding.detail is None
                    else f"{DriftCheck.REASONS[finding.state]} ({finding.detail})"
                ),
                fix=DriftCheck.FIXES[finding.state],
            )
            for finding in report.findings
        ]
        self.logger.debug("Found %d drifted files.", len(checks))
        return checks

    def _folder_checks(self, config: HarnessConfig, scope: AiToolScope, manifest: Manifest) -> List[DoctorCheck]:
        """Name the files of the chosen tools' folders that are neither managed, team-owned nor an exception.

        Args:
            config (HarnessConfig): The configuration.
            scope (AiToolScope): The scope.
            manifest (Manifest): The manifest of the scope.

        Returns:
            List[DoctorCheck]: One failure per unmanaged file, each path once.
        """
        try:
            adapters = self.lookup.ai_tools(config, scope, self.scope)
        except SERegistryError as error:
            self.logger.warning(
                "The tool folders of the %s scope are not checked: %s.", scope.value, type(error).__name__
            )
            return []
        managed = [entry.path for entry in manifest.files]
        checks: Dict[str, DoctorCheck] = {}
        for adapter in adapters:
            try:
                folder = ToolFolder(
                    self.roots.of(scope), adapter.tool_folders(scope), managed, adapter.folder_exceptions(scope)
                )
            except SEAdapterScopeUnsupported as error:
                self.logger.warning("The folders of %s are not checked: %s.", adapter.ID, type(error).__name__)
                continue
            for path in folder.unmanaged():
                checks[path] = DoctorCheck(
                    section=CheckSection.DRIFT,
                    status=CheckStatus.FAIL,
                    subject=path,
                    detail=ToolFolder.UNMANAGED_DETAIL,
                    fix=folder.fix(path),
                )
        self.logger.debug("Found %d unmanaged files.", len(checks))
        return list(checks.values())

    def _review_checks(self, root: Path, manifest: Manifest) -> List[DoctorCheck]:
        """Warn about the scan findings of the changed team-owned files of one scope.

        Args:
            root (Path): The root of the scope.
            manifest (Manifest): The manifest of the scope.

        Returns:
            List[DoctorCheck]: One warning per finding, never a failure.
        """
        checks = [
            DoctorCheck(
                section=CheckSection.DRIFT,
                status=CheckStatus.WARN,
                subject=finding.path,
                detail=f"team-owned file changed, line {finding.line}: {finding.what}",
                fix=self.REVIEW_FIX,
            )
            for finding in OwnedFileReview(root, self.console).findings(manifest)
        ]
        self.logger.debug("Found %d findings in changed team-owned files.", len(checks))
        return checks

    def _server_checks(self, root: Path, manifest: Manifest) -> List[DoctorCheck]:
        """Warn about the MCP servers of the key-managed files of one scope, without writing those files.

        Args:
            root (Path): The root of the scope.
            manifest (Manifest): The manifest of the scope.

        Returns:
            List[DoctorCheck]: One warning per finding, or one warning when a file cannot be read as servers.
        """
        paths = [entry.path for entry in manifest.files if entry.keys is not None]
        try:
            findings = self.mcp_check.review_team(root, paths)
        except SEMcpServerFileUnparsable as error:
            self.logger.warning("The MCP servers are not checked: %s.", type(error).__name__)
            return [
                DoctorCheck(
                    section=CheckSection.DRIFT,
                    status=CheckStatus.WARN,
                    subject="mcp servers",
                    detail=error.cause,
                    fix=error.action,
                )
            ]
        self.logger.debug("Found %d findings about MCP servers.", len(findings))
        return [
            DoctorCheck(
                section=CheckSection.DRIFT,
                status=CheckStatus.WARN,
                subject=finding.path,
                detail=f"server {finding.server}: {finding.what}",
                fix=self.SERVER_FIXES[finding.kind],
            )
            for finding in findings
        ]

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

    def _pack_checks(self, config: HarnessConfig) -> List[DoctorCheck]:
        """Report the commands the language packs lack, without ever raising.

        Args:
            config (HarnessConfig): The configuration.

        Returns:
            List[DoctorCheck]: One warning per lack, or one failure for a pack that refuses its entry.
        """
        section = CheckSection.PROJECT_SCOPE
        try:
            lacks = self.packs.lacks(config)
        except SELanguagePackError as error:
            self.logger.warning("The language pack %s cannot be used: %s.", error.pack_id, type(error).__name__)
            return [
                DoctorCheck(
                    section=section,
                    status=CheckStatus.FAIL,
                    subject=error.pack_id,
                    detail=error.cause,
                    fix=error.action,
                )
            ]
        except (SERegistryError, SEPackSetPackInvalid) as error:
            self.logger.warning("The language packs cannot be loaded: %s.", type(error).__name__)
            return []
        return [
            DoctorCheck(section=section, status=CheckStatus.WARN, subject=lack.pack, detail=lack.message)
            for lack in lacks
        ]

    def _mcp_checks(self) -> List[DoctorCheck]:
        """Report the lack of the optional MCP library.

        Returns:
            List[DoctorCheck]: One information line when the library is not installed, none otherwise.

        Notes:
            - An information line counts as neither a problem nor a warning, so the exit code is unchanged.
        """
        if self.library.available():
            self.logger.debug("The MCP library is installed.")
            return []
        self.logger.warning("The MCP library is not installed.")
        return [
            DoctorCheck(
                section=CheckSection.PROJECT_SCOPE,
                status=CheckStatus.INFO,
                subject="mcp",
                detail="the MCP library is not installed, so hscaffold mcp serve cannot run",
                fix="Run: pip install 'harness-scaffold[mcp]'",
            )
        ]

    def _show_section(self, diagnostic: Diagnostic, section: CheckSection) -> None:
        """Print one section, when it has something to show.

        Args:
            diagnostic (Diagnostic): The diagnostic.
            section (CheckSection): The section to print.
        """
        checks = [check for check in diagnostic.checks if check.section == section]
        scope = self.SECTION_SCOPES.get(section)
        paths = diagnostic.manifests.model_dump()
        listed = scope is not None and scope.value in paths
        if not checks and not listed:
            self.logger.debug("Section %s has nothing to print.", section.value)
            return
        self.console.text(self.SECTION_TITLES[section])
        if scope is not None and listed:
            self.console.text(f"  manifest {paths[scope.value]}")
        for check in checks:
            self.console.line(
                self.STATUS_LINES[check.status],
                f"{self.STATUS_WORDS[check.status]}  {check.subject}  {check.detail}",
            )
            if check.fix:
                self.console.line(LineKind.NEXT_STEP, f"fix: {check.fix}")

    def _result_line(self, diagnostic: Diagnostic) -> str:
        """Build the last line of the report.

        Args:
            diagnostic (Diagnostic): The diagnostic.

        Returns:
            str: The healthy line, or the counts with the exit code.
        """
        if diagnostic.problems == 0 and diagnostic.warnings == 0 and diagnostic.usage_error is None:
            self.logger.debug("The installation is healthy.")
            return self.HEALTHY
        return (
            f"Result: {diagnostic.problems} problems, {diagnostic.warnings} warnings, "
            f"exit code {int(diagnostic.exit_code)}"
        )

    async def _tool_checks(self, config: HarnessConfig, scope: AiToolScope, manifest: Manifest) -> List[DoctorCheck]:
        """Check the adapters of one scope.

        Args:
            config (HarnessConfig): The configuration.
            scope (AiToolScope): The scope.
            manifest (Manifest): The manifest of the scope.

        Returns:
            List[DoctorCheck]: The lines of the adapters.

        Notes:
            - The common layer ``agents-md`` has no program: it is reported as present with its file count, and
              ``check_available`` is not called. Its lacks are warned like every adapter's.
        """
        section = self.SECTIONS[scope]
        try:
            adapters = self.lookup.ai_tools(config, scope, self.scope)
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
            count = len([entry for entry in manifest.files if entry.tool == adapter.ID])
            if isinstance(adapter, AgentsMdAdapter):
                detail = f"common layer, {count} managed files"
                checks.append(DoctorCheck(section=section, status=CheckStatus.OK, subject=adapter.ID, detail=detail))
                availability = None
            else:
                availability = await adapter.check_available()
            if availability is None:
                self.logger.debug("The common layer has no program to find.")
            elif availability.installed:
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
            mapping = adapter.hook_mapping()
            guard = None if mapping is None else mapping.fail_closed_lack()
            if guard is not None:
                checks.append(
                    DoctorCheck(section=section, status=CheckStatus.WARN, subject=adapter.ID, detail=guard.message)
                )
        checks.extend(self.length.checks(config, adapters, scope, self.roots.of(scope), section))
        return checks

    async def _git_host_checks(self, config: HarnessConfig) -> List[DoctorCheck]:
        """Check the credential of the Git host and its scopes, through the adapter only.

        Args:
            config (HarnessConfig): The configuration.

        Returns:
            List[DoctorCheck]: The lines of the Git host section, with no credential value in them.
        """
        section = CheckSection.GIT_HOST
        host = config.git.host.value
        try:
            adapter = self.lookup.git_host(config)
        except SERegistryError as error:
            self.logger.warning("The Git host %s cannot be loaded: %s.", host, type(error).__name__)
            return [
                DoctorCheck(
                    section=section, status=CheckStatus.WARN, subject=host, detail=error.cause, fix=error.action
                )
            ]
        try:
            access = await adapter.check_access()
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

    async def _team_checks(self, config: HarnessConfig) -> List[DoctorCheck]:
        """Check the people of the team, through the adapter of the Git host only.

        Args:
            config (HarnessConfig): The configuration.

        Returns:
            List[DoctorCheck]: The lines of the Team section, none when the adapter cannot be loaded.
        """
        if config.team is None:
            self.logger.debug("The configuration has no team.")
            return []
        try:
            adapter = self.lookup.git_host(config)
        except SERegistryError as error:
            self.logger.warning(
                "The Team section is left out, as the Git host is not loaded: %s.", type(error).__name__
            )
            return []
        self.team_check = TeamCheck(
            self._config_path(), config.team, adapter, PersonalSettingsFile(home=self.roots.home)
        )
        return await self.team_check.checks()

    ############################
    # Publicly Exposed Methods #
    ############################

    def display(self, diagnostic: Diagnostic) -> None:
        """Print the doctor report.

        Args:
            diagnostic (Diagnostic): The diagnostic to print.

        Notes:
            - Everything goes through the console, in the order of S-F3-02.
        """
        self.console.header("doctor", f"engine {diagnostic.engine_version}")
        if diagnostic.usage_error:
            self.console.line(LineKind.FAILED, diagnostic.usage_error)
            if diagnostic.usage_fix:
                self.console.line(LineKind.NEXT_STEP, diagnostic.usage_fix)
        order: List[CheckSection] = [
            CheckSection.PROJECT_SCOPE,
            CheckSection.GLOBAL_SCOPE,
            CheckSection.DRIFT,
            CheckSection.BOTH_SCOPES,
            CheckSection.GIT_HOST,
            CheckSection.TEAM,
            CheckSection.CAPTURE,
        ]
        for section in order:
            self._show_section(diagnostic, section)
        self.console.text(self._result_line(diagnostic))
        self.logger.info("Printed the doctor report of %d checks.", len(diagnostic.checks))

    async def diagnose(self) -> Diagnostic:
        """Examine the installation and build the diagnostic.

        Returns:
            Diagnostic: The facts of the run.

        Raises:
            SETerminalNonInteractiveError: When the input ends before an answer about an MCP server (raised by the
                prompts).
        """
        scopes = [self.scope] if self.scope else list(self.SCOPES)
        self.team_check = None
        config, usage_error, usage_fix = self._diagnose_config()
        checks: List[DoctorCheck] = []
        manifests: Dict[str, str] = {}
        installed: Dict[AiToolScope, Manifest] = {}
        self.installed = installed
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
        if config is not None and not self.drift_only and AiToolScope.PROJECT in installed:
            checks.extend(self._pack_checks(config))
            checks.extend(SandboxCheck(self.roots, config, self.sandbox).checks())
            checks.extend(await self.withdrawals.checks(config))
            checks.extend(await self.company.checks(config))
        if not self.drift_only:
            checks.extend(self._mcp_checks())
        if self.git_host and not self.drift_only and config is not None:
            self.logger.debug("Checking the Git host and the team.")
            checks.extend(await self._git_host_checks(config))
            checks.extend(await self._team_checks(config))
        if not self.drift_only and config is not None and config.gui is not None and config.gui.is_declared:
            checks.extend(CaptureCheck(config.gui, self.capture).checks())
        for scope, manifest in installed.items():
            checks.extend(self._drift_checks(self.roots.of(scope), manifest))
            if config is not None:
                checks.extend(self._folder_checks(config, scope, manifest))
            checks.extend(self._review_checks(self.roots.of(scope), manifest))
            if not self.drift_only:
                checks.extend(self._server_checks(self.roots.of(scope), manifest))
        if not self.drift_only and len(installed) == 2:
            checks.extend(self._common_checks(installed))
        self.logger.info("Diagnosed %d scopes with %d checks.", len(installed), len(checks))
        return Diagnostic(
            engine_version=self.engine_version,
            manifests=DiagnosticManifests.model_validate(manifests),
            checks=checks,
            usage_error=usage_error,
            usage_fix=usage_fix,
        )

    async def doctor(self) -> ExitCode:
        """Diagnose the installation, print the report and review the changed team-owned files.

        Returns:
            ExitCode: The exit code of the diagnostic.

        Notes:
            - A manifest is saved only when the review recorded a new hash.
        """
        diagnostic = await self.diagnose()
        self.display(diagnostic)
        if self.team_check is not None:
            self.team_check.record()
        for scope, manifest in self.installed.items():
            root = self.roots.of(scope)
            reviewed = OwnedFileReview(root, self.console).review(manifest)
            if reviewed != manifest:
                ManifestFile().save(reviewed, ManifestFile().location(root))
        self.logger.info("Doctor ended with exit code %d.", int(diagnostic.exit_code))
        return diagnostic.exit_code
