from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.file.lock.lock import FileLock
from hscaffold.core.file.text.text import TextFile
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
from hscaffold.module.ticket.finish.exception import SETicketFinishBranchRefused, SETicketFinishCheckFailed
from hscaffold.module.ticket.finish.publish.publish import FinishPublish
from hscaffold.module.ticket.finish.rebuild.rebuild import FinishRebuild
from hscaffold.module.ticket.finish.selection.selection import FinishSelection
from hscaffold.module.ticket.flow import TicketFlow
from hscaffold.module.ticket.progress.progress import TicketProgressFile
from hscaffold.module.ticket.push.approval.exception import SETicketPushAwaiting
from hscaffold.module.ticket.push.approval.gate import PushApprovalGate
from hscaffold.module.ticket.push.pipeline.pipeline import MergePipeline
from hscaffold.module.ticket.start.rule.mergeable.set import MergeableFileSet


class TicketFinish(AsyncRunnable):
    """The finish of one ticket: its one commit, its push and its pull request (UC-F5-08).

    Attributes:
        BRANCH (ClassVar[str]): The work branch of a ticket.
        MESSAGE (ClassVar[str]): The message of the commit and the title of the pull request.
        TICKET_FILE (ClassVar[str]): The file that holds the title and the description of the ticket.
        COMMIT_EVENT (ClassVar[str]): The event of the commit.
        PULL_REQUEST_EVENT (ClassVar[str]): The event of the pull request.
        NO_PULL_REQUEST_EVENT (ClassVar[str]): The event of a host that opens no pull request.
        FOREIGN_LINE (ClassVar[str]): The line printed for a changed file the ticket does not own.
        COMMIT_LINE (ClassVar[str]): The line printed for the commit.
        PULL_REQUEST_LINE (ClassVar[str]): The line printed for the pull request.
        NO_PULL_REQUEST_LINE (ClassVar[str]): The line printed when the host has no pull requests.
        FINISH_LOCK (ClassVar[str]): The lock file of the finish, below the common Git directory.
        LOCK_TIMEOUT_S (ClassVar[float]): The seconds to wait at most for that lock.
        root (Path): The main checkout.
        ticket_id (str): The ticket.
        console (TerminalConsole): The console everything is printed through.
        host (Optional[GitHostAdapter]): The Git host adapter, the configured one after ``initialize``.
        mergeable (Optional[MergeableFileSet]): The mergeable files, those of the packs after ``initialize``.
        git (GitProcess): The Git runner.
        exit_code (ExitCode): ``FAILURE`` until ``run`` has ended, then ``SUCCESS``.
        branch (str): The work branch, empty until ``initialize``.
        own_files (List[str]): The files the ticket owns.
        foreign (List[str]): The changed files left out of the commit.
        commit (Optional[str]): The sha of the commit of the ticket.
        pushed (bool): Whether the branch was pushed.
        pull_request (Optional[PullRequest]): The pull request of the branch.
        config (Optional[HarnessConfig]): The configuration of the project.
        rebuild (Optional[FinishRebuild]): The rebuild of the commit, made by ``initialize``.
        packs (Optional[PackSet]): The pack set of the done check, or ``None`` for the default one.
        report (Optional[DoneReport]): The report of the done check, ``None`` until it ran.
        lock (Optional[FileLock]): The finish lock, ``None`` until ``run`` takes it.
        logger (Logger): The logger of the class.

    Notes:
        - **Nothing is committed before ``initialize`` returns.**
        - **Nothing is committed unless the done check passes.** It runs each time the commit is still to be made,
          and never once the commit exists.
        - That check is the push run (REQ-T06-32): it may reuse the last passing verdict, even when the base branch
          moved, provided the project's CI runs the whole suite on the merge. A host whose hosting features are off
          keeps every check (D47).
        - With no changed own file there is no code to check: the commit is refused without a check, which would
          otherwise write its evidence in the ticket's folder and give the commit something to hold.
        - The commit and the push run under the finish lock, so that two runs of one checkout never push at once.
        - A second run finds the commit of the ticket, and adds no event twice.
        - **Nothing here merges a pull request.**
    """

    BRANCH: ClassVar[str] = "feature/{ticket}"
    MESSAGE: ClassVar[str] = "{ticket}: {title}"
    TICKET_FILE: ClassVar[str] = "TICKET.md"
    COMMIT_EVENT: ClassVar[str] = "Committed {commit} on {branch}"
    PULL_REQUEST_EVENT: ClassVar[str] = "Pull request: {url}"
    NO_PULL_REQUEST_EVENT: ClassVar[str] = "Pushed {branch}: the Git host opens no pull request"
    FOREIGN_LINE: ClassVar[str] = "{path} is not a file of {ticket}, so it is not committed."
    COMMIT_LINE: ClassVar[str] = "{ticket}: one commit {commit} on {branch}"
    PULL_REQUEST_LINE: ClassVar[str] = "{ticket}: pull request {url}"
    NO_PULL_REQUEST_LINE: ClassVar[str] = (
        "{ticket}: {branch} is pushed, and no pull request was opened: the Git host has none."
    )
    FINISH_LOCK: ClassVar[str] = "hscaffold/finish.lock"
    LOCK_TIMEOUT_S: ClassVar[float] = 60.0

    def __init__(
        self,
        root: Path,
        ticket_id: str,
        console: Optional[TerminalConsole] = None,
        host: Optional[GitHostAdapter] = None,
        mergeable: Optional[MergeableFileSet] = None,
        git: Optional[GitProcess] = None,
        packs: Optional[PackSet] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the finish.

        Args:
            root (Path): The main checkout.
            ticket_id (str): The ticket.
            console (Optional[TerminalConsole]): The console to use, a new one when ``None``.
            host (Optional[GitHostAdapter]): The Git host adapter, the configured one when ``None``.
            mergeable (Optional[MergeableFileSet]): The mergeable files, those of the packs when ``None``.
            git (Optional[GitProcess]): The Git runner, a new one when ``None``.
            packs (Optional[PackSet]): The pack set of the done check, a new one when ``None``.
            logger (Optional[Logger]): The logger to use, a module logger when ``None``.
        """
        super().__init__()
        self.root = root
        self.ticket_id = ticket_id
        self.console = console if console else TerminalConsole()
        self.host = host
        self.mergeable = mergeable
        self.git = git if git else GitProcess()
        self.exit_code = ExitCode.FAILURE
        self.branch = ""
        self.own_files: List[str] = []
        self.foreign: List[str] = []
        self.commit: Optional[str] = None
        self.pushed = False
        self.pull_request: Optional[PullRequest] = None
        self.config: Optional[HarnessConfig] = None
        self.rebuild: Optional[FinishRebuild] = None
        self.packs = packs
        self.report: Optional[DoneReport] = None
        self.lock: Optional[FileLock] = None
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _ticket_text(self) -> str:
        """Read the ``TICKET.md`` of the ticket.

        Returns:
            str: The text, empty when the file is missing.
        """
        path = TicketFlow(self.root, self.console).folder(self.ticket_id) / self.TICKET_FILE
        if not path.is_file():
            self.logger.debug("The ticket %s has no %s.", self.ticket_id, self.TICKET_FILE)
            return ""
        return TextFile().read(path)

    def _record(self, event: str) -> None:
        """Add an event to the progress file, unless that exact text is already there.

        Args:
            event (str): The text of the event.
        """
        progress = TicketProgressFile(TicketFlow(self.root, self.console).folder(self.ticket_id))
        if event in progress.events():
            self.logger.debug("The event is already in the progress file of %s.", self.ticket_id)
            return
        progress.add_event(event)
        self.logger.debug("Recorded an event of %s.", self.ticket_id)

    async def _check(self) -> None:
        """Run the done check as the push run on the code about to be committed, when an own file changed.

        Raises:
            SETicketFinishCheckFailed: When the check did not pass.
            SETicketToolMissing: When a program of a check is not installed.
            SEGitError: When Git fails.

        Notes:
            - The push run runs every check, unless the last passing verdict can be reused. Then it runs only the merge
              onto the development branch, the install and convention steps, and the documents.
        """
        selection = FinishSelection(self.root, self.git)
        own, _ = selection.split(await selection.changed(), self.own_files)
        if not own:
            self.logger.debug("No own file of %s changed, so no check runs.", self.ticket_id)
            return
        check = DoneCheck(self.root, self.console, self.packs, MergePipeline(host=self.host))
        self.logger.debug("Checking %s as the push run.", self.ticket_id)
        self.report = await check.check(self.ticket_id, self.own_files, push=True)
        if not self.report.passed:
            self.logger.error("The done check of %s failed.", self.ticket_id)
            raise SETicketFinishCheckFailed(
                f"The done check of {self.ticket_id} failed, so nothing is committed.",
                "Fix the failures it lists, then finish the ticket again.",
            )
        self.logger.debug("The done check of %s passed.", self.ticket_id)

    async def _take_lock(self) -> None:
        """Wait for the finish lock of the repository, without blocking the event loop.

        Raises:
            SELockTimeoutError: When the lock is not taken within ``LOCK_TIMEOUT_S``.
            SELockUnavailableError: When the lock file cannot be created or opened.
            SEGitError: When Git fails.
        """
        output = await self.git.call(["rev-parse", "--git-common-dir"], self.root)
        self.lock = FileLock((self.root / output.strip()).resolve() / self.FINISH_LOCK)
        await self.lock.wait(self.LOCK_TIMEOUT_S)
        self.logger.debug("Took the finish lock of %s.", self.ticket_id)

    async def _make_commit(self, rebuild: FinishRebuild, base: str) -> str:
        """Make the one commit of the ticket from its own changed files, and report the others.

        Args:
            rebuild (FinishRebuild): The rebuild of the commit.
            base (str): The base of the commit.

        Returns:
            str: The full sha of the commit.

        Raises:
            SETicketFinishNoChange: When no own file changed.
            SETicketFinishConflict: When no rule merges the two sides of a file.
            SETicketFinishRegenerationFailed: When a generated file cannot be written again.
            SEGitError: When Git fails.
        """
        selection = FinishSelection(self.root, self.git)
        own, self.foreign = selection.split(await selection.changed(), self.own_files)
        for path in self.foreign:
            self.logger.warning("The file %s is not a file of %s.", path, self.ticket_id)
            self.console.line(LineKind.WARNING, self.FOREIGN_LINE.format(path=path, ticket=self.ticket_id))
        commit = await rebuild.build(base, own, self.message())
        self.logger.debug("Made the commit of %s.", self.ticket_id)
        return commit

    ############################
    # Publicly Exposed Methods #
    ############################

    def title(self) -> str:
        """Read the title of the ticket from the first heading of its ``TICKET.md``.

        Returns:
            str: The text after ``<ID>: ``, empty when the file or the line is missing.
        """
        heading = next((line for line in self._ticket_text().splitlines() if line.startswith("# ")), "")
        title = heading.partition(f"{self.ticket_id}: ")[2].strip()
        self.logger.debug("Read a title of %d characters.", len(title))
        return title

    def message(self) -> str:
        """Write the message of the commit.

        Returns:
            str: The ID and the title, or the ID alone when the ticket has no title.
        """
        title = self.title()
        self.logger.debug("Writing the message of %s.", self.ticket_id)
        return self.MESSAGE.format(ticket=self.ticket_id, title=title) if title else self.ticket_id

    async def initialize(self) -> None:
        """Pass the push gate again, then read what the commit needs.

        Raises:
            SETicketIdInvalid: When the ID is not valid.
            SETicketConfigRefused: When ``harness.yaml`` cannot be used.
            SETicketModuleOff: When the tickets module is off.
            SETicketPlanMissing: When the ticket has no plan.
            SETicketPushAwaiting: When the push is not approved.
            SETicketPushRefused: When an agent wrote the approval.
            SETicketFinishBranchRefused: When the work branch is a long-lived one.
        """
        flow = TicketFlow(self.root, self.console)
        identifier = flow.ticket_id(self.ticket_id)
        config = flow.harness()
        if not await PushApprovalGate(self.root, self.console).check(identifier, complete=True):
            self.logger.error("The push of %s is not approved.", identifier)
            raise SETicketPushAwaiting(
                f"The push of {identifier} is not approved.",
                "Run the ticket, review its code, then approve the push.",
            )
        self.config = config
        if self.host is None:
            self.host = AdapterLookup().git_host(config, GitCaller.AGENT)
        if self.mergeable is None:
            self.mergeable = MergeableFileSet(PackSet().packs(config))
        self.own_files = DoneCheck(self.root, self.console).own_files(identifier)
        self.branch = self.BRANCH.format(ticket=identifier)
        if self.branch in self.host.long_lived_branches():
            self.logger.error("The work branch %s is a long-lived one.", self.branch)
            raise SETicketFinishBranchRefused(
                f"The branch {self.branch} is a long-lived branch, so nothing is committed on it.",
                "Set git.main-branch and git.development-branch to other branches.",
            )
        self.rebuild = FinishRebuild(
            self.root, identifier, self.branch, config.git.development_branch, self.mergeable, self.git
        )
        self.logger.debug("Initialised the finish of %s.", identifier)

    async def run(self) -> None:
        """Check the code and make the commit unless it exists, push its branch and open its pull request.

        Raises:
            SETicketFinishCheckFailed: When the done check fails before the commit.
            SETicketToolMissing: When a program of a check is not installed.
            SELockTimeoutError: When another holder keeps the finish lock.
            SELockUnavailableError: When the lock file cannot be created or opened.
            SETicketFinishNoChange: When no own file changed and no commit of the ticket exists.
            SETicketFinishConflict: When no rule merges the two sides of a file.
            SETicketFinishRegenerationFailed: When a generated file cannot be written again.
            SETicketFinishPushFailed: When the push fails twice.
            SETicketFinishPullRequestFailed: When the pull request cannot be opened.
            SEGitError: When Git fails.
        """
        if self.rebuild is None or self.host is None or self.config is None:
            self.logger.error("The finish of %s was not initialised.", self.ticket_id)
            return
        base = await self.rebuild.base()
        if await self.rebuild.existing(base) is None:
            await self._check()
        await self._take_lock()
        commit = await self.rebuild.existing(base)
        if commit is None:
            commit = await self._make_commit(self.rebuild, base)
        self.commit = commit
        self.console.line(
            LineKind.DONE, self.COMMIT_LINE.format(ticket=self.ticket_id, commit=commit, branch=self.branch)
        )
        self._record(self.COMMIT_EVENT.format(commit=commit, branch=self.branch))
        publish = FinishPublish(self.root, self.host, self.git)
        await publish.push(self.branch)
        self.pushed = True
        message = self.message()
        self.pull_request = await publish.open_pull_request(
            self.branch,
            self.config.git.development_branch,
            message,
            self._ticket_text() or message,
            self.config.git.automerge_label,
        )
        if self.pull_request is None:
            self.console.line(
                LineKind.INFORMATION, self.NO_PULL_REQUEST_LINE.format(ticket=self.ticket_id, branch=self.branch)
            )
            self._record(self.NO_PULL_REQUEST_EVENT.format(branch=self.branch))
        else:
            url = self.pull_request.address
            self.console.line(LineKind.DONE, self.PULL_REQUEST_LINE.format(ticket=self.ticket_id, url=url))
            self._record(self.PULL_REQUEST_EVENT.format(url=url))
        self.exit_code = ExitCode.SUCCESS
        self.logger.info("Finished %s.", self.ticket_id)

    async def close(self) -> None:
        """Remove the temporary worktree of the rebuild, when one is left, and release the finish lock.

        Raises:
            SEGitError: When the clean-up fails after a successful run.
            OSError: When the clean-up fails after a successful run.
        """
        if self.rebuild is None:
            self.logger.debug("The finish of %s made nothing to clean up.", self.ticket_id)
            return
        try:
            await self.rebuild.remove()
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
