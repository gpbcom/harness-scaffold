from __future__ import annotations

# Standard library imports
import asyncio
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional, Sequence

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.file.lock.lock import FileLock
from hscaffold.core.git.exception import SEGitError
from hscaffold.core.git.process.process import GitProcess
from hscaffold.core.runnable.asynchronous import AsyncRunnable
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.theme.enums import LineKind
from hscaffold.extension.adapter.git.host import GitHostAdapter
from hscaffold.extension.adapter.lookup.lookup import AdapterLookup
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.extension.adapter.git.enums import GitCaller
from hscaffold.model.extension.adapter.git.pull.request.request import PullRequest
from hscaffold.model.module.ticket.done.report.report import DoneReport
from hscaffold.module.setup.generation.pack.set import PackSet
from hscaffold.module.ticket.done.check.check import DoneCheck
from hscaffold.module.ticket.finish.exception import SETicketFinishBranchRefused
from hscaffold.module.ticket.finish.finish import TicketFinish
from hscaffold.module.ticket.finish.fixup.checkout.checkout import FixupCheckout
from hscaffold.module.ticket.finish.fixup.commit.commit import FixupCommit
from hscaffold.module.ticket.finish.fixup.exception import (
    SETicketFixupCheckFailed,
    SETicketFixupPathHeld,
    SETicketFixupPathUnchanged,
    SETicketFixupRefused,
    SETicketFixupSubjectEmpty,
)
from hscaffold.module.ticket.finish.publish.publish import FinishPublish
from hscaffold.module.ticket.flow import TicketFlow
from hscaffold.module.ticket.plan.fact.fact import PlannerFacts
from hscaffold.module.ticket.progress.progress import TicketProgressFile
from hscaffold.module.ticket.push.approval.gate import PushApprovalGate
from hscaffold.module.ticket.start.rule.mergeable.set import MergeableFileSet


class TicketFixup(AsyncRunnable):
    """The fix-up commit of a finished ticket on its open pull request (UC-F5-13).

    Attributes:
        EVENT (ClassVar[str]): The event of a pushed fix-up.
        PUSHED_LINE (ClassVar[str]): The line printed for the pushed fix-up.
        PULL_REQUEST_LINE (ClassVar[str]): The line printed for the pull request.
        NOTHING_LINE (ClassVar[str]): The line printed when the fix-up is already pushed.
        DRY_RUN_LINE (ClassVar[str]): The line printed by a dry run.
        root (Path): The main checkout.
        ticket_id (str): The finished ticket.
        subject (str): What the fix-up fixes.
        paths (List[str]): The paths to commit, with forward slashes.
        dry_run (bool): Whether nothing is committed nor pushed.
        console (TerminalConsole): The console everything is printed through.
        host (Optional[GitHostAdapter]): The Git host adapter, the configured one after ``initialize``.
        mergeable (Optional[MergeableFileSet]): The mergeable files, those of the packs after ``initialize``.
        packs (Optional[PackSet]): The pack set of the done check, or ``None`` for the default one.
        git (GitProcess): The Git runner.
        exit_code (ExitCode): ``FAILURE`` until ``run`` has ended well, then ``SUCCESS``.
        branch (str): The ticket's branch, empty until ``initialize``.
        checkout (Optional[Path]): The checkout that holds the fix.
        old_head (Optional[str]): The head of the remote branch before the fix-up.
        new_head (Optional[str]): The head pushed.
        commit (Optional[str]): The sha of the fix-up commit.
        merge_commit (Optional[str]): The sha of the merge of the development branch, when one was made.
        pushed (bool): Whether this run pushed the branch.
        pull_request (Optional[PullRequest]): The open pull request.
        report (Optional[DoneReport]): The report of the done check, ``None`` until it ran.
        config (Optional[HarnessConfig]): The configuration of the project.
        finder (Optional[FixupCheckout]): The checks of the checkout and the branch, made by ``initialize``.
        fixer (Optional[FixupCommit]): The maker of the fix-up commit, made by ``initialize``.
        lock (Optional[FileLock]): The finish lock, ``None`` until ``run`` takes it.
        logger (Logger): The logger of the class.

    Notes:
        - **Only a person runs it**: a process started for an agent is refused.
        - **Nothing is committed unless the done check passes**, and the branch is never rebuilt nor force-pushed.
        - A commit kept by a failed push was checked before it was made, so it is pushed without a second check.
        - **A dry run never commits nor pushes**, a kept commit included.
        - The commit and the push run under the finish lock, which ``close`` releases.
    """

    EVENT: ClassVar[str] = "Fix-up: {subject}, pushed {head}"
    PUSHED_LINE: ClassVar[str] = "{ticket}: fix-up {commit} pushed to {branch}, head {old} to {new}"
    PULL_REQUEST_LINE: ClassVar[str] = "{ticket}: pull request {url}"
    NOTHING_LINE: ClassVar[str] = "{ticket}: the fix-up {commit} is already pushed, so nothing is pushed."
    DRY_RUN_LINE: ClassVar[str] = (
        "{ticket}: dry run, nothing committed: {paths} would be committed as {message} on {branch}."
    )

    def __init__(
        self,
        root: Path,
        ticket_id: str,
        subject: str,
        paths: Sequence[str],
        dry_run: bool = False,
        console: Optional[TerminalConsole] = None,
        host: Optional[GitHostAdapter] = None,
        mergeable: Optional[MergeableFileSet] = None,
        packs: Optional[PackSet] = None,
        git: Optional[GitProcess] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the fix-up.

        Args:
            root (Path): The main checkout.
            ticket_id (str): The finished ticket.
            subject (str): What the fix-up fixes.
            paths (Sequence[str]): The paths to commit.
            dry_run (bool): Whether nothing is committed nor pushed.
            console (Optional[TerminalConsole]): The console to use, a new one when ``None``.
            host (Optional[GitHostAdapter]): The Git host adapter, the configured one when ``None``.
            mergeable (Optional[MergeableFileSet]): The mergeable files, those of the packs when ``None``.
            packs (Optional[PackSet]): The pack set of the done check, a new one when ``None``.
            git (Optional[GitProcess]): The Git runner, a new one when ``None``.
            logger (Optional[Logger]): The logger to use, a module logger when ``None``.
        """
        super().__init__()
        self.root = root
        self.ticket_id = ticket_id
        self.subject = subject
        self.paths: List[str] = [path.replace("\\", "/") for path in paths]
        self.dry_run = dry_run
        self.console = console if console else TerminalConsole()
        self.host = host
        self.mergeable = mergeable
        self.packs = packs
        self.git = git if git else GitProcess()
        self.exit_code = ExitCode.FAILURE
        self.branch = ""
        self.checkout: Optional[Path] = None
        self.old_head: Optional[str] = None
        self.new_head: Optional[str] = None
        self.commit: Optional[str] = None
        self.merge_commit: Optional[str] = None
        self.pushed = False
        self.pull_request: Optional[PullRequest] = None
        self.report: Optional[DoneReport] = None
        self.config: Optional[HarnessConfig] = None
        self.finder: Optional[FixupCheckout] = None
        self.fixer: Optional[FixupCommit] = None
        self.lock: Optional[FileLock] = None
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _refuse_start(self) -> None:
        """Refuse an agent, a blank subject and an empty list of paths.

        Raises:
            SETicketFixupRefused: When the process was started for an agent.
            SETicketFixupSubjectEmpty: When the subject is blank.
            SETicketFixupPathUnchanged: When no path is named.
        """
        if self.console.probe.environment.get(PushApprovalGate.AGENT_VARIABLE):
            self.logger.error("An agent started the fix-up of %s.", self.ticket_id)
            raise SETicketFixupRefused(
                f"Only a person runs the fix-up of {self.ticket_id}, not an agent.",
                "Read the fix, then run the command yourself.",
            )
        if not self.subject.strip():
            self.logger.error("The subject of the fix-up of %s is blank.", self.ticket_id)
            raise SETicketFixupSubjectEmpty(
                f"The subject of the fix-up of {self.ticket_id} is empty.",
                "Say what it fixes with --subject.",
            )
        if not self.paths:
            self.logger.error("No path is named for the fix-up of %s.", self.ticket_id)
            raise SETicketFixupPathUnchanged(
                f"No path is named for the fix-up of {self.ticket_id}.",
                "Name each changed file to commit.",
            )
        self.logger.debug("The fix-up of %s may start.", self.ticket_id)

    def _require_changed(self, changed: List[str]) -> None:
        """Refuse the first path that has no change against the branch.

        Args:
            changed (List[str]): The paths that differ from the branch.

        Raises:
            SETicketFixupPathUnchanged: When a named path is not changed.
        """
        unchanged = next((path for path in self.paths if path not in changed), None)
        if unchanged is not None:
            self.logger.error("The path %s of %s has no change.", unchanged, self.ticket_id)
            raise SETicketFixupPathUnchanged(
                f"The path {unchanged} has no change against {self.branch}.",
                "Name only the files the fix changed.",
            )
        self.logger.debug("Every path of %s is changed.", self.ticket_id)

    def _require_free(self) -> None:
        """Refuse a path another open ticket holds.

        Raises:
            SETicketFixupPathHeld: When another open ticket holds a named path.
        """
        tickets = TicketFlow(self.root, self.console).folder(self.ticket_id).parent
        for holding in PlannerFacts(self.root, tickets).held(self.ticket_id):
            for path in self.paths:
                if any(path == name or (name.endswith("/") and path.startswith(name)) for name in holding.files):
                    self.logger.error("The path %s is held by %s.", path, holding.ticket)
                    raise SETicketFixupPathHeld(
                        f"The path {path} is held by the open ticket {holding.ticket}.",
                        f"Finish {holding.ticket} first, or leave the path out.",
                    )
        self.logger.debug("No open ticket holds a path of %s.", self.ticket_id)

    def _print_dry_run(self, fixer: FixupCommit) -> None:
        """Say what would be committed, and end the run well.

        Args:
            fixer (FixupCommit): The maker of the fix-up commit.
        """
        self.console.line(
            LineKind.INFORMATION,
            self.DRY_RUN_LINE.format(
                ticket=self.ticket_id,
                paths=", ".join(self.paths),
                message=fixer.message(self.subject),
                branch=self.branch,
            ),
        )
        self.exit_code = ExitCode.SUCCESS
        self.logger.info("Ran the fix-up of %s dry.", self.ticket_id)

    def _report_push(self) -> None:
        """Add the event to the progress file once, then print what was pushed."""
        progress = TicketProgressFile(TicketFlow(self.root, self.console).folder(self.ticket_id))
        event = self.EVENT.format(subject=self.subject.strip(), head=self.new_head)
        if event not in progress.events():
            progress.add_event(event)
        self.console.line(
            LineKind.DONE,
            self.PUSHED_LINE.format(
                ticket=self.ticket_id, commit=self.commit, branch=self.branch, old=self.old_head, new=self.new_head
            ),
        )
        if self.pull_request is not None:
            url = self.pull_request.address
            self.console.line(LineKind.DONE, self.PULL_REQUEST_LINE.format(ticket=self.ticket_id, url=url))
        self.logger.info("Pushed the fix-up of %s.", self.ticket_id)

    async def _check(self, checkout: Path) -> None:
        """Run the done check on the ticket's changes with the fix.

        Args:
            checkout (Path): The checkout that holds the fix.

        Raises:
            SETicketFixupCheckFailed: When the check did not pass.
            SETicketPlanMissing: When the ticket has no plan.
            SETicketToolMissing: When a program of a check is not installed.
            SEGitError: When Git fails.
        """
        check = DoneCheck(checkout, self.console, self.packs)
        files = check.own_files(self.ticket_id)
        files += [path for path in self.paths if path not in files]
        self.report = await check.check(self.ticket_id, files)
        if not self.report.passed:
            self.logger.error("The done check of %s failed.", self.ticket_id)
            raise SETicketFixupCheckFailed(
                f"The done check of {self.ticket_id} failed, so nothing is committed.",
                "Fix the failures it lists, then run the fix-up again.",
            )
        self.logger.debug("The done check of %s passed.", self.ticket_id)

    async def _take_lock(self) -> None:
        """Wait for the finish lock of the repository, in a thread.

        Raises:
            SELockTimeoutError: When the lock is not taken within ``TicketFinish.LOCK_TIMEOUT_S``.
            SELockUnavailableError: When the lock file cannot be created or opened.
            SEGitError: When Git fails.
        """
        output = await self.git.call(["rev-parse", "--git-common-dir"], self.root)
        self.lock = FileLock((self.root / output.strip()).resolve() / TicketFinish.FINISH_LOCK)
        await asyncio.to_thread(self.lock.acquire, TicketFinish.LOCK_TIMEOUT_S)
        self.logger.debug("Took the finish lock of %s.", self.ticket_id)

    async def _make_commit(self, fixer: FixupCommit) -> str:
        """Merge the development branch in when it conflicts, then commit the named paths.

        Args:
            fixer (FixupCommit): The maker of the fix-up commit.

        Returns:
            str: The full sha of the fix-up commit.

        Raises:
            SETicketFixupConflict: When no rule resolves a conflict.
            SEGitError: When Git fails.
        """
        if await fixer.conflicts():
            self.merge_commit = await fixer.merge_development()
        commit = await fixer.commit(self.paths, self.subject)
        self.logger.debug("Made the fix-up commit of %s.", self.ticket_id)
        return commit

    ############################
    # Publicly Exposed Methods #
    ############################

    async def initialize(self) -> None:
        """Check who runs the fix-up and what it was given, then find the checkout and the branch.

        Raises:
            SETicketIdInvalid: When the ID is not valid.
            SETicketConfigRefused: When ``harness.yaml`` cannot be used.
            SETicketModuleOff: When the tickets module is off.
            SETicketFixupRefused: When the process was started for an agent.
            SETicketFixupSubjectEmpty: When the subject is blank.
            SETicketFixupPathUnchanged: When no path is named.
            SETicketFinishBranchRefused: When the ticket's branch is a long-lived one.
            SEGitError: When Git fails.
        """
        flow = TicketFlow(self.root, self.console)
        self.ticket_id = flow.ticket_id(self.ticket_id)
        config = flow.harness()
        self._refuse_start()
        self.config = config
        if self.host is None:
            self.host = AdapterLookup().git_host(config, GitCaller.AGENT)
        if self.mergeable is None:
            self.mergeable = MergeableFileSet(PackSet().packs(config))
        development = config.git.development_branch
        finder = FixupCheckout(self.root, self.ticket_id, development, self.host, self.git)
        checkout = await finder.locate()
        branch = finder.branch()
        if branch in self.host.long_lived_branches():
            self.logger.error("The branch %s of the ticket is a long-lived one.", branch)
            raise SETicketFinishBranchRefused(
                f"The branch {branch} is a long-lived branch, so nothing is committed on it.",
                "Set git.main-branch and git.development-branch to other branches.",
            )
        self.finder = finder
        self.checkout = checkout
        self.branch = branch
        self.fixer = FixupCommit(self.root, checkout, self.ticket_id, branch, development, self.mergeable, self.git)
        self.logger.debug("Initialised the fix-up of %s.", self.ticket_id)

    async def run(self) -> None:
        """Check the fix, commit the named paths unless a commit is kept, and push them to the pull request.

        Raises:
            SETicketFixupNotFinished: When the ticket is merged or not finished.
            SETicketFixupRemoteMoved: When the remote branch moved since the fetch.
            SETicketFixupPathUnchanged: When a named path has no change.
            SETicketFixupPathHeld: When another open ticket holds a named path.
            SETicketFixupCheckFailed: When the done check fails.
            SETicketFixupConflict: When no rule resolves a conflict with the development branch.
            SETicketFinishPushFailed: When the push fails twice, the commit being kept.
            SELockTimeoutError: When another holder keeps the finish lock.
            SELockUnavailableError: When the lock file cannot be created or opened.
            SEGitError: When Git fails.
        """
        if self.finder is None or self.fixer is None or self.host is None or self.checkout is None:
            self.logger.error("The fix-up of %s was not initialised.", self.ticket_id)
            return
        self.pull_request = await self.finder.verify(self.checkout)
        self.old_head = self.finder.fetched
        kept = await self.fixer.kept(self.subject)
        if kept is None:
            changed = await self.fixer.changed(self.paths)
            done = None if changed else await self.fixer.pushed(self.subject)
            if done is not None:
                self.console.line(LineKind.INFORMATION, self.NOTHING_LINE.format(ticket=self.ticket_id, commit=done))
                self.exit_code = ExitCode.SUCCESS
                self.logger.info("The fix-up of %s is already pushed.", self.ticket_id)
                return
            self._require_changed(changed)
            self._require_free()
            await self._check(self.checkout)
        if self.dry_run:
            self._print_dry_run(self.fixer)
            return
        await self._take_lock()
        kept = await self.fixer.kept(self.subject)
        self.commit = kept if kept is not None else await self._make_commit(self.fixer)
        await self.finder.unmoved(self.checkout)
        head = (await self.git.call(["rev-parse", f"refs/heads/{self.branch}"], self.root)).strip()
        await FinishPublish(self.checkout, self.host, self.git).push(self.branch)
        self.pushed = True
        self.new_head = head
        self._report_push()
        self.exit_code = ExitCode.SUCCESS
        self.logger.info("Fixed up %s.", self.ticket_id)

    async def close(self) -> None:
        """Remove the temporary worktree, when one is left, and release the finish lock.

        Raises:
            SEGitError: When the clean-up fails after a successful run.
            OSError: When the clean-up fails after a successful run.
        """
        if self.fixer is None:
            self.logger.debug("The fix-up of %s made nothing to clean up.", self.ticket_id)
            return
        try:
            await self.fixer.remove()
        except (SEGitError, OSError) as error:
            if self.exit_code == ExitCode.SUCCESS:
                self.logger.error("The clean-up of %s failed: %s.", self.ticket_id, type(error).__name__)
                raise
            self.logger.warning(
                "The clean-up of %s failed during a failed run: %s.", self.ticket_id, type(error).__name__
            )
        finally:
            if self.lock is not None:
                self.lock.release()
