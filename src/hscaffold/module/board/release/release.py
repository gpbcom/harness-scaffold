from __future__ import annotations

# Standard library imports
import asyncio
import shutil
import tempfile
from logging import Logger, getLogger
from pathlib import Path, PurePosixPath
from typing import ClassVar, List, Optional, Tuple

# First-party imports
from hscaffold.core.credential.exception import SECredentialError
from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.exception import SETerminalNonInteractiveError
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.theme.enums import LineKind
from hscaffold.core.terminal.prompt.confirm import ConfirmPrompt
from hscaffold.core.terminal.prompt.enums import ConfirmAnswer
from hscaffold.extension.adapter.git.host import GitHostAdapter
from hscaffold.extension.adapter.lookup.lookup import AdapterLookup
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.extension.adapter.git.degradation.degradation import Degradation
from hscaffold.model.extension.adapter.git.enums import CheckState, GitCaller, GitHostCapability
from hscaffold.model.extension.adapter.git.exception import (
    SEGitHostNotFoundError,
    SEGitHostRefusedError,
    SEGitHostUnauthorizedError,
)
from hscaffold.model.extension.adapter.git.run.workflow.run import WorkflowRun
from hscaffold.model.module.board.release.change.change import ReleaseChange
from hscaffold.model.module.board.release.enums import ReleaseState
from hscaffold.model.module.board.release.record.record import ReleaseRecord
from hscaffold.model.module.ticket.approval.enums import ApprovalKind
from hscaffold.module.board.flow import BoardFlow
from hscaffold.module.board.release.definition.listing.listing import ReleaseListing
from hscaffold.module.board.release.document.document import ReleaseDocuments
from hscaffold.module.board.release.exception import (
    SEReleaseBranchNotPushed,
    SEReleaseCredentialMissing,
    SEReleaseReserved,
    SEReleaseSuiteFailed,
    SEReleaseWorkflowRefused,
)
from hscaffold.module.board.release.history.history import ReleaseHistory
from hscaffold.module.board.release.report.report import ReleaseReports
from hscaffold.module.board.release.suite.factory.factory import ReleaseSuitesFactory
from hscaffold.module.board.release.version.version import ReleaseVersions
from hscaffold.module.setup.generation.pack.set import PackSet
from hscaffold.module.ticket.approval.file.file import ApprovalFile
from hscaffold.module.ticket.approval.guard import ApprovalGuard


class ReleaseFlow(BoardFlow):
    """The flow behind ``hscaffold release`` (UC-F6-06, FL-F6-02, BR-F6-03).

    Attributes:
        AGENT_VARIABLE (ClassVar[str]): The variable that is set, and not empty, in a process started for an agent.
        CONFIRM_QUESTION (ClassVar[str]): The question that asks to start the release.
        DECLINED (ClassVar[str]): The sentence printed when nothing is started.
        FOLLOW_INTERVAL_S (ClassVar[float]): The wait between two follows of a run, in seconds.
        FOLLOW_TIMEOUT_S (ClassVar[float]): The longest time a run is followed, in seconds.
        INPUT (ClassVar[str]): The name of the input of the release workflow.
        NOT_DONE (ClassVar[Tuple[str, ...]]): The steps a local release leaves to the person.
        UPGRADE (ClassVar[str]): The command that writes the pipeline files again.
        PLAN (ClassVar[str]): The line that gives the last tag, the version and the number of changes.
        NO_TAG (ClassVar[str]): What stands for a last tag when there is none.
        WRITTEN (ClassVar[str]): The line printed for a written file.
        NOT_DONE_LINE (ClassVar[str]): The line printed for a step that is not done.
        COMMANDS (ClassVar[Tuple[str, ...]]): The Git commands a person types, with their placeholders.
        COMMANDS_TITLE (ClassVar[str]): The line that introduces the Git commands.
        STATE_LINE (ClassVar[str]): The line printed for the state of a followed run.
        KEEP_APPROVAL (ClassVar[str]): The line that asks the person to keep the approval of a release on the host.
        TIMED_OUT (ClassVar[str]): The line printed when the follow time is over.
        version (Optional[str]): The version asked for, ``None`` for the next minor one.
        dry_run (bool): Whether nothing is started or written.
        local (bool): Whether the release is made on this machine even on a host with workflows.
        host (Optional[GitHostAdapter]): The host given, ``None`` until the flow asks for it.
        packs (Optional[PackSet]): The language packs, ``None`` for a new set.
        guard (Optional[ApprovalGuard]): The approval guard, ``None`` for one built from the configuration.
        listing (bool): Whether the releases of the roadmap are only listed.
        logger (Logger): The logger of the flow.

    Notes:
        - **An agent never starts a release**, and the person confirms a release on the host (REQ-T08-04).
        - **A listing starts nothing**, so an agent may list the releases (UC-F6-10, BR-F6-10).
        - **The flow never commits, merges, tags, pushes or creates a branch** (BR-F6-03).
        - No credential is logged or printed.
        - **A release asks the person named for it** in ``team.approvers.release`` before any suite runs or any
          workflow starts (UC-F9-05, BR-F9-02).
        - **A release on the host is approved once, by the person who starts it.** The host's release job, a
          ``--local`` run in the host's CI, asks and records nothing, as its identity is never that person
          (BR-F9-03).
    """

    AGENT_VARIABLE: ClassVar[str] = "HSCAFFOLD_AGENT"
    CONFIRM_QUESTION: ClassVar[str] = "Start the release?"
    DECLINED: ClassVar[str] = "Nothing started."
    FOLLOW_INTERVAL_S: ClassVar[float] = 10.0
    FOLLOW_TIMEOUT_S: ClassVar[float] = 3600.0
    INPUT: ClassVar[str] = "version"
    NOT_DONE: ClassVar[Tuple[str, ...]] = ("pull request", "merge", "tag", "publication")
    UPGRADE: ClassVar[str] = "hscaffold upgrade"
    PLAN: ClassVar[str] = "Last tag: {last}. Version: {version}. Changes: {count}."
    NO_TAG: ClassVar[str] = "none"
    WRITTEN: ClassVar[str] = "Wrote {path}."
    NOT_DONE_LINE: ClassVar[str] = "Not done: {step}."
    COMMANDS_TITLE: ClassVar[str] = "Run these commands to finish the release:"
    COMMANDS: ClassVar[Tuple[str, ...]] = (
        "git switch -c release/{version} {development}",
        "git add CHANGELOG.md docs/releases/v{version}",
        'git commit -m "Release v{version}"',
        "git switch {main}",
        "git merge --no-ff release/{version}",
        "git tag v{version}",
        "git switch {development}",
        "git merge --no-ff release/{version}",
        "git branch -d release/{version}",
    )
    STATE_LINE: ClassVar[str] = "Release run {state}: {address}"
    TIMED_OUT: ClassVar[str] = "The release continues on the host: {address}"
    KEEP_APPROVAL: ClassVar[str] = "Commit {path} to keep the approval with the release."

    def __init__(
        self,
        root: Path,
        version: Optional[str] = None,
        dry_run: bool = False,
        local: bool = False,
        host: Optional[GitHostAdapter] = None,
        packs: Optional[PackSet] = None,
        console: Optional[TerminalConsole] = None,
        guard: Optional[ApprovalGuard] = None,
        listing: bool = False,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the flow.

        Args:
            root (Path): The project root.
            version (Optional[str]): The version to release, the next minor one when ``None``.
            dry_run (bool): Start and write nothing.
            local (bool): Release on this machine even when the host has workflows.
            host (Optional[GitHostAdapter]): The Git host, built from the configuration when ``None``.
            packs (Optional[PackSet]): The language packs, a new set when ``None``.
            console (Optional[TerminalConsole]): The console to use, a new one when ``None``.
            guard (Optional[ApprovalGuard]): The approval guard, built from the configuration when ``None``.
            listing (bool): List the releases of the roadmap and start nothing.
            logger (Optional[Logger]): The logger to use, a module logger when ``None``.
        """
        super().__init__(root, console)
        self.version = version
        self.dry_run = dry_run
        self.local = local
        self.host = host
        self.packs = packs
        self.guard = guard
        self.listing = listing
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _by_agent(self) -> bool:
        """Tell whether the process was started for an agent.

        Returns:
            bool: ``True`` when ``AGENT_VARIABLE`` is set and not empty.
        """
        return bool(self.console.probe.environment.get(self.AGENT_VARIABLE))

    def _refuse_agent(self) -> None:
        """Refuse a release started for an agent.

        Raises:
            SEReleaseReserved: When the process was started for an agent.
        """
        if self._by_agent():
            self.logger.error("An agent started the release.")
            raise SEReleaseReserved(
                "A release is reserved to a person.",
                "Run hscaffold release yourself, from your own terminal.",
            )

    def _in_host_job(self, adapter: GitHostAdapter) -> bool:
        """Tell whether this run is the release job of the host.

        Args:
            adapter (GitHostAdapter): The Git host.

        Returns:
            bool: ``True`` for a ``--local`` run where the variable that the host's CI sets is not empty.
        """
        return self.local and bool(self.console.probe.environment.get(adapter.CI_FLAG))

    def _print_commands(self, config: HarnessConfig, version: str) -> None:
        """Print what a local release does not do, and the Git commands a person types.

        Args:
            config (HarnessConfig): The validated ``harness.yaml``.
            version (str): The version.
        """
        for step in self.NOT_DONE:
            self.console.line(LineKind.SKIPPED, self.NOT_DONE_LINE.format(step=step))
        self.console.line(LineKind.NEXT_STEP, self.COMMANDS_TITLE)
        for command in self.COMMANDS:
            text = command.format(
                version=version, main=config.git.main_branch, development=config.git.development_branch
            )
            self.console.write(text)
        self.logger.debug("Printed %d Git commands.", len(self.COMMANDS))

    def _is_final(self, run: WorkflowRun) -> bool:
        """Tell whether a run is over.

        Args:
            run (WorkflowRun): The run.

        Returns:
            bool: ``True`` unless the run is pending.
        """
        return run.state != CheckState.PENDING

    def _numbers(self, changes: List[ReleaseChange]) -> List[int]:
        """Give the pull request numbers of the changes.

        Args:
            changes (List[ReleaseChange]): The changes.

        Returns:
            List[int]: The numbers, sorted and with no repeat.
        """
        return sorted({change.number for change in changes if change.number is not None})

    async def _approve(self, config: HarnessConfig, adapter: GitHostAdapter, version: str, head: str) -> Optional[Path]:
        """Ask the person named for releases, and print the line of the approval.

        Args:
            config (HarnessConfig): The validated ``harness.yaml``.
            adapter (GitHostAdapter): The Git host.
            version (str): The version.
            head (str): The head commit of the development branch.

        Returns:
            Optional[Path]: The file that holds the record, from the project root, ``None`` without a team.

        Raises:
            SEApprovalError: When the approval is refused or cannot be recorded.
        """
        guard = self.guard if self.guard else ApprovalGuard(self.root, config, self.console, adapter)
        folder = self.root / ReleaseDocuments.NOTES_FOLDER / f"v{version}"
        record = await guard.approve(ApprovalKind.RELEASE, version, guard.hash_of(head), folder)
        if record is None:
            self.logger.debug("No approval is recorded for the release %s.", version)
            return None
        self.console.line(LineKind.DONE, guard.line(record))
        self.logger.info("Approved the release %s.", version)
        return (folder / ApprovalFile.FILE_NAME).relative_to(self.root)

    async def _local(
        self, config: HarnessConfig, adapter: GitHostAdapter, version: str, last_tag: Optional[str], head: str
    ) -> None:
        """Run the suites here, write the documents and print what is left to the person.

        Args:
            config (HarnessConfig): The validated ``harness.yaml``.
            adapter (GitHostAdapter): The Git host.
            version (str): The version.
            last_tag (Optional[str]): The last tag, if any.
            head (str): The head commit of the development branch.

        Raises:
            SEApprovalError: When the approval is refused or cannot be recorded.
        """
        if self._in_host_job(adapter):
            self.logger.info("The release job of the host asks no approval, the person gave it when starting it.")
        else:
            await self._approve(config, adapter, version, head)
        history = ReleaseHistory(self.root)
        changes = await history.changes(last_tag, config.git.development_branch)
        folder = Path(tempfile.mkdtemp(prefix="hscaffold-release-"))
        try:
            suites = ReleaseSuitesFactory(self.root, config, folder, self.packs).create()
            await suites.execute()
            reports = ReleaseReports()
            results = reports.read(folder, suites.names)
            documents = ReleaseDocuments(self.root)
            notes, report, raw = documents.paths(version)
            record = ReleaseRecord(
                version=version,
                tag=f"v{version}",
                branch=f"release/{version}",
                from_commit=head,
                last_tag=last_tag,
                suites=results,
                verdict=reports.verdict(results),
                changes=changes,
                notes_path=notes,
                report_path=report,
                raw_reports_dir=raw,
                pull_requests=self._numbers(changes),
                state=ReleaseState.WRITTEN,
            )
            written = await asyncio.to_thread(documents.write, record, folder)
        finally:
            shutil.rmtree(folder, ignore_errors=True)
        for path in written:
            self.console.line(LineKind.DONE, self.WRITTEN.format(path=path))
        self._print_commands(config, version)
        self.logger.info("Wrote %d release documents.", len(written))

    async def _check_access(self, adapter: GitHostAdapter) -> None:
        """Check that the person's credential works.

        Args:
            adapter (GitHostAdapter): The Git host.

        Raises:
            SEReleaseCredentialMissing: When the credential is missing or refused.
        """
        try:
            await asyncio.to_thread(adapter.check_access)
        except (SEGitHostUnauthorizedError, SECredentialError) as error:
            self.logger.error("The credential cannot be used (%s).", type(error).__name__)
            raise SEReleaseCredentialMissing(
                "The credential of the host is missing or refused.",
                "Create your own credential on the host, as it is yours to create.",
            ) from error

    async def _confirmed(self) -> bool:
        """Ask the person to start the release.

        Returns:
            bool: ``True`` only when the person answered yes.
        """
        try:
            answer = ConfirmPrompt(self.console, self.CONFIRM_QUESTION, "--yes", default=False).ask()
        except SETerminalNonInteractiveError:
            self.logger.warning("The question ended with no usable answer, which is read as no.")
            answer = ConfirmAnswer.NO
        return answer == ConfirmAnswer.YES

    async def _start(self, adapter: GitHostAdapter, config: HarnessConfig, version: str) -> Optional[WorkflowRun]:
        """Start the release workflow on the development branch.

        Args:
            adapter (GitHostAdapter): The Git host.
            config (HarnessConfig): The validated ``harness.yaml``.
            version (str): The version.

        Returns:
            Optional[WorkflowRun]: The run, ``None`` when the host degraded and its ``instead`` was printed.

        Raises:
            SEReleaseWorkflowRefused: When the host refuses or does not find the workflow.
        """
        files = adapter.pipeline_files(config)
        if isinstance(files, Degradation):
            self.console.line(LineKind.WARNING, f"{files.reason} {files.instead}")
            return None
        path = files[0].path
        try:
            started = await asyncio.to_thread(
                adapter.start_workflow,
                PurePosixPath(path).name,
                config.git.development_branch,
                {self.INPUT: version},
            )
        except (SEGitHostRefusedError, SEGitHostNotFoundError) as error:
            self.logger.error("The host did not start the workflow (%s).", type(error).__name__)
            raise SEReleaseWorkflowRefused(
                f"The host did not start the release workflow {path}.",
                f"Check that the file is on the host, or run {self.UPGRADE}.",
            ) from error
        if isinstance(started, Degradation):
            self.logger.warning("The host degraded %s: %s", started.operation, started.reason)
            self.console.line(LineKind.WARNING, f"{started.reason} {started.instead}")
            return None
        return started

    async def _follow(self, adapter: GitHostAdapter, run: WorkflowRun) -> None:
        """Follow a run until it is over or the time is out.

        Args:
            adapter (GitHostAdapter): The Git host.
            run (WorkflowRun): The run started.

        Raises:
            SEReleaseSuiteFailed: When the run failed.
        """
        loop = asyncio.get_running_loop()
        deadline = loop.time() + self.FOLLOW_TIMEOUT_S
        current = run
        while True:
            followed = await asyncio.to_thread(adapter.follow_run, current)
            if isinstance(followed, Degradation):
                self.logger.warning("The host degraded %s: %s", followed.operation, followed.reason)
                self.console.line(LineKind.WARNING, f"{followed.reason} {followed.instead}")
                return
            current = followed
            if self._is_final(current):
                break
            if loop.time() >= deadline:
                self.logger.warning("The follow time of the run is over.")
                self.console.line(LineKind.WARNING, self.TIMED_OUT.format(address=current.address))
                return
            await asyncio.sleep(self.FOLLOW_INTERVAL_S)
        self.console.line(
            LineKind.INFORMATION, self.STATE_LINE.format(state=current.state.value, address=current.address)
        )
        if current.state == CheckState.FAILURE:
            self.logger.error("The release run %s failed.", current.id)
            raise SEReleaseSuiteFailed(
                f"The release run failed: {current.address}.",
                "Fix the failing step on the host, then release again.",
            )

    async def _on_host(self, adapter: GitHostAdapter, config: HarnessConfig, version: str) -> None:
        """Start the release workflow on the host, after the confirmation, and follow it.

        Args:
            adapter (GitHostAdapter): The Git host.
            config (HarnessConfig): The validated ``harness.yaml``.
            version (str): The version.

        Raises:
            SEReleaseBranchNotPushed: When the development branch is not on the remote.
            SEApprovalError: When the approval is refused or cannot be recorded.
        """
        await self._check_access(adapter)
        if not await ReleaseHistory(self.root).pushed(config.git.development_branch):
            self.logger.error("The branch %s is not pushed.", config.git.development_branch)
            raise SEReleaseBranchNotPushed(
                f"The branch {config.git.development_branch} is not on the remote.",
                "Push it, then release again.",
            )
        if not await self._confirmed():
            self.console.line(LineKind.INFORMATION, self.DECLINED)
            return
        head = await ReleaseHistory(self.root).head(config.git.development_branch)
        approvals = await self._approve(config, adapter, version, head)
        if approvals is not None:
            self.console.line(LineKind.NEXT_STEP, self.KEEP_APPROVAL.format(path=approvals.as_posix()))
        run = await self._start(adapter, config, version)
        if run is None:
            return
        self.logger.info("Started the release workflow of %s.", version)
        await self._follow(adapter, run)

    ############################
    # Publicly Exposed Methods #
    ############################

    async def release(self) -> int:
        """Release a version on the host, or write its files here, or list the releases of the roadmap.

        Returns:
            int: ``0`` on success, on a dry run, on a declined confirmation, on a degradation and on a time-out.
                A listing gives ``1`` when the releases page is refused.

        Raises:
            SEReleaseDefinitionPageUnreadable: If the releases page of a listing cannot be read.
            SEReleaseReserved: If an agent started the process.
            SEReleaseVersionRefused: If the version is refused.
            SEReleaseCredentialMissing: If the person's credential is missing or refused.
            SEReleaseBranchNotPushed: If the development branch is not on the remote.
            SEReleaseWorkflowRefused: If the host refuses the workflow.
            SEReleaseSuiteFailed: If a suite or the host run failed.
            SEReleaseReportMissing: If a suite left no report.
            SEBoardConfigRefused: If ``harness.yaml`` cannot be used.
            SEBoardModuleOff: If the board module is off.
            SEApprovalByAgent: If an agent asks for the approval.
            SEApprovalCredentialMissing: If the person's credential is missing.
            SEApprovalNotInTeam: If the person is not in the team.
            SEApprovalNotNamed: If the person is not named for releases.
            SEApprovalUnreadable: If the approvals file cannot be read.
            SEApprovalUnwritable: If the approvals file cannot be written.
        """
        config = self.harness()
        if self.listing:
            code = await ReleaseListing(self.root, config, self.console).show()
            self.logger.info("Listed the releases of the roadmap.")
            return code
        self._refuse_agent()
        adapter = self.host if self.host else AdapterLookup().git_host(config, GitCaller.PERSON)
        history = ReleaseHistory(self.root)
        tags = await history.tags()
        versions = ReleaseVersions()
        last_tag = versions.last_tag(tags)
        version = versions.choose(self.version, tags)
        development = config.git.development_branch
        changes = await history.changes(last_tag, development)
        last = last_tag if last_tag else self.NO_TAG
        self.console.line(LineKind.INFORMATION, self.PLAN.format(last=last, version=version, count=len(changes)))
        if self.dry_run:
            self.logger.info("Dry run of the release %s.", version)
            return ExitCode.SUCCESS
        if self.local or GitHostCapability.WORKFLOWS not in adapter.CAPABILITIES:
            await self._local(config, adapter, version, last_tag, await history.head(development))
        else:
            await self._on_host(adapter, config, version)
        self.logger.info("Released %s.", version)
        return ExitCode.SUCCESS
