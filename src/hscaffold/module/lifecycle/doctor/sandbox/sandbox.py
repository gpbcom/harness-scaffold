from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import ClassVar, List, Optional

# First-party imports
from hscaffold.extension.adapter.ai.claude.sandbox.sandbox import ClaudeCodeSandbox
from hscaffold.model.core.config.ai.tool.enums import AiToolScope
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.core.config.orchestrator.enums import SandboxRequirement
from hscaffold.model.module.lifecycle.doctor.check.check import DoctorCheck
from hscaffold.model.module.lifecycle.doctor.check.enums import CheckSection, CheckStatus
from hscaffold.model.module.lifecycle.root.roots import ScopeRoots
from hscaffold.module.lifecycle.doctor.section.section import DoctorSection


class SandboxCheck(DoctorSection):
    """The doctor's lines about Claude Code's sandbox.

    Attributes:
        SUBJECT (ClassVar[str]): What the lines are about.
        ON_DETAIL (ClassVar[str]): The sandbox is on in the person's own sessions.
        OFF_DETAIL (ClassVar[str]): The sandbox is off in the person's own sessions.
        OFF_FIX (ClassVar[str]): Where the user manual says how to turn it on.
        UNAVAILABLE_DETAIL (ClassVar[str]): The sandbox cannot run, so writing runs go on without it.
        REFUSED_DETAIL (ClassVar[str]): The sandbox cannot run and the project requires it.
        UNAVAILABLE_FIX (ClassVar[str]): What to do where the sandbox cannot run.
        roots (ScopeRoots): The root folder of each scope.
        config (HarnessConfig): The configuration of the harness.
        sandbox (ClaudeCodeSandbox): The sandbox of Claude Code.
        logger (Logger): Logger instance.

    Notes:
        - **Nothing is written**: the person's settings files are only read.
    """

    SUBJECT: ClassVar[str] = "sandbox"
    ON_DETAIL: ClassVar[str] = "on in your own Claude Code sessions"
    OFF_DETAIL: ClassVar[str] = "off in your own Claude Code sessions"
    OFF_FIX: ClassVar[str] = (
        'See docs/manual/f03-harness-lifecycle.md, section "Turn on Claude Code\'s sandbox in your own sessions".'
    )
    UNAVAILABLE_DETAIL: ClassVar[str] = (
        "it cannot run on this machine, so writing runs go on under the allowed tools, the deny list and the hooks"
    )
    REFUSED_DETAIL: ClassVar[str] = (
        "it cannot run on this machine, so orchestrator.sandbox: required refuses every writing run"
    )
    UNAVAILABLE_FIX: ClassVar[str] = "Install bubblewrap and socat on Linux, or use WSL2 on Windows."

    def __init__(
        self,
        roots: ScopeRoots,
        config: HarnessConfig,
        sandbox: Optional[ClaudeCodeSandbox] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the check, reading nothing.

        Args:
            roots (ScopeRoots): The root folder of each scope.
            config (HarnessConfig): The configuration of the harness.
            sandbox (Optional[ClaudeCodeSandbox]): The sandbox of Claude Code, a new one when ``None``.
            logger (Optional[Logger]): Logger to use, a module logger when ``None``.
        """
        self.roots = roots
        self.config = config
        self.sandbox = sandbox if sandbox else ClaudeCodeSandbox()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _line(self, status: CheckStatus, detail: str, fix: Optional[str] = None) -> DoctorCheck:
        """Build one line about the sandbox.

        Args:
            status (CheckStatus): The status.
            detail (str): What was found.
            fix (Optional[str]): What to do about it, if anything.

        Returns:
            DoctorCheck: The line, in the section of the project scope.
        """
        return DoctorCheck(
            section=CheckSection.PROJECT_SCOPE, status=status, subject=self.SUBJECT, detail=detail, fix=fix
        )

    ############################
    # Publicly Exposed Methods #
    ############################

    def checks(self) -> List[DoctorCheck]:
        """Say whether the sandbox can run and whether the person's own sessions use it.

        Returns:
            List[DoctorCheck]: No line when Claude Code is not a tool of the project scope. Otherwise one line when the
                sandbox cannot run, a failure if the project requires it, then one line about the person's sessions.
        """
        if not any(
            entry.id.value == ClaudeCodeSandbox.ADAPTER_ID and entry.scope == AiToolScope.PROJECT
            for entry in self.config.ai_tools
        ):
            self.logger.debug("Claude Code is not a tool of the project, so its sandbox is not checked.")
            return []
        checks: List[DoctorCheck] = []
        if not self.sandbox.available():
            orchestrator = self.config.orchestrator
            if orchestrator is not None and orchestrator.sandbox is SandboxRequirement.REQUIRED:
                self.logger.warning("The required sandbox cannot run here.")
                checks.append(self._line(CheckStatus.FAIL, self.REFUSED_DETAIL, self.UNAVAILABLE_FIX))
            else:
                self.logger.warning("The sandbox cannot run here.")
                checks.append(self._line(CheckStatus.INFO, self.UNAVAILABLE_DETAIL, self.UNAVAILABLE_FIX))
        if self.sandbox.interactive_on(self.roots.of(AiToolScope.PROJECT), self.roots.home):
            checks.append(self._line(CheckStatus.INFO, self.ON_DETAIL))
        else:
            checks.append(self._line(CheckStatus.INFO, self.OFF_DETAIL, self.OFF_FIX))
        self.logger.info("Checked the sandbox of Claude Code with %d lines.", len(checks))
        return checks
