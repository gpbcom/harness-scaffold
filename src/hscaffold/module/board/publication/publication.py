from __future__ import annotations

# Standard library imports
import asyncio
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Optional, Tuple

# First-party imports
from hscaffold.core.credential.exception import SECredentialError
from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.git.process.process import GitProcess
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.theme.enums import LineKind
from hscaffold.extension.adapter.git.host import GitHostAdapter
from hscaffold.extension.adapter.lookup.lookup import AdapterLookup
from hscaffold.model.extension.adapter.git.degradation.degradation import Degradation
from hscaffold.model.extension.adapter.git.enums import GitCaller, GitHostCapability
from hscaffold.model.extension.adapter.git.exception import (
    SEGitHostNotFoundError,
    SEGitHostRefusedError,
    SEGitHostReservedError,
    SEGitHostUnauthorizedError,
    SEGitHostUnreachableError,
)
from hscaffold.model.extension.adapter.git.pull.request.request import PullRequest
from hscaffold.module.board.flow import BoardFlow
from hscaffold.module.board.publication.branch.branch import PublicationBranch
from hscaffold.module.board.publication.exception import (
    SEPublicationAutomergeRefused,
    SEPublicationBodyUnreadable,
    SEPublicationBranchRefused,
    SEPublicationCredentialMissing,
    SEPublicationPullRequestRefused,
    SEPublicationPushFailed,
)


class BranchPublication(BoardFlow):
    """The flow behind ``hscaffold board publish`` (UC-F6-04, BR-F6-01).

    Attributes:
        AUTOMERGE_LABEL (ClassVar[str]): The label used when ``git.automerge-label`` is not set.
        LABEL_COLOUR (ClassVar[str]): The colour of the label when it is created.
        BRANCH_LINE (ClassVar[str]): The line that names the branch.
        BASE_LINE (ClassVar[str]): The line that names the base of the branch.
        ADDRESS_LINE (ClassVar[str]): The line that gives the address of the pull request.
        NOT_PUSHED_LINE (ClassVar[str]): The line printed when the host cannot push.
        NO_PULL_REQUEST_LINE (ClassVar[str]): The line printed for a host with no pull requests.
        MERGE_TITLE (ClassVar[str]): The line that introduces the merge commands.
        MERGE_COMMANDS (ClassVar[Tuple[str, ...]]): The Git commands a person types to merge, with placeholders.
        DEGRADED_LINE (ClassVar[str]): The line printed for what the host could not do.
        NO_AUTOMERGE_LINE (ClassVar[str]): The line that says the pull request waits for a person.
        root (Path): The project root.
        console (TerminalConsole): The console everything is printed through.
        title (Optional[str]): The title of the pull request, the branch name when ``None`` or blank.
        body_file (Optional[Path]): The file that holds the body of the pull request.
        host (Optional[GitHostAdapter]): The Git host given, ``None`` to build it from the configuration.
        git (Optional[GitProcess]): The runner of Git, ``None`` for a new one.
        logger (Logger): The logger of the flow.

    Notes:
        - **The flow never merges, deletes, protects, starts a workflow or releases** (REQ-T08-04): the merge is the
          automerge of the host.
        - **No credential, title or body is logged or printed by the flow.**
        - Every host call runs in a thread, as the Git push of the adapters calls ``asyncio.run``.
    """

    AUTOMERGE_LABEL: ClassVar[str] = "automerge"
    LABEL_COLOUR: ClassVar[str] = "0e8a16"
    BRANCH_LINE: ClassVar[str] = "Branch: {branch}"
    BASE_LINE: ClassVar[str] = "Base: {base}"
    ADDRESS_LINE: ClassVar[str] = "Pull request: {address}"
    NOT_PUSHED_LINE: ClassVar[str] = "Nothing is pushed: {reason} {instead}"
    NO_PULL_REQUEST_LINE: ClassVar[str] = (
        "No pull request: the host {host} has none, so a person merges {branch} into {base}."
    )
    MERGE_TITLE: ClassVar[str] = "Type these commands to merge it:"
    MERGE_COMMANDS: ClassVar[Tuple[str, ...]] = ("git switch {base}", "git merge --no-ff {branch}")
    DEGRADED_LINE: ClassVar[str] = "{reason} {instead}"
    NO_AUTOMERGE_LINE: ClassVar[str] = "The pull request {address} exists but will not merge by itself."

    def __init__(
        self,
        root: Path,
        title: Optional[str] = None,
        body_file: Optional[Path] = None,
        host: Optional[GitHostAdapter] = None,
        console: Optional[TerminalConsole] = None,
        git: Optional[GitProcess] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the flow.

        Args:
            root (Path): The project root.
            title (Optional[str]): The title of the pull request, the branch name when ``None``.
            body_file (Optional[Path]): The file that holds the body, an empty body when ``None``.
            host (Optional[GitHostAdapter]): The Git host, built from the configuration when ``None``.
            console (Optional[TerminalConsole]): The console to use, a new one when ``None``.
            git (Optional[GitProcess]): The runner of Git, a new one when ``None``.
            logger (Optional[Logger]): The logger to use, a module logger when ``None``.
        """
        super().__init__(root, console)
        self.title = title
        self.body_file = body_file
        self.host = host
        self.git = git
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _body(self) -> str:
        """Read the body of the pull request.

        Returns:
            str: The text of the body file, empty without one.

        Raises:
            SEPublicationBodyUnreadable: If the file cannot be read as UTF-8 text.
        """
        if self.body_file is None:
            self.logger.debug("The pull request has no body file.")
            return ""
        try:
            return self.body_file.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError) as error:
            self.logger.error("The body file cannot be read (%s).", type(error).__name__)
            raise SEPublicationBodyUnreadable(
                f"The body file {self.body_file} cannot be read as UTF-8 text.",
                "Give --body-file a readable UTF-8 text file.",
            ) from error

    def _warn(self, reason: str, instead: str) -> None:
        """Print what the host could not do, as a warning.

        Args:
            reason (str): Why the host could not do it.
            instead (str): What a person does instead.
        """
        self.logger.warning("The host could not do a step of the publication.")
        self.console.line(LineKind.WARNING, self.DEGRADED_LINE.format(reason=reason, instead=instead))

    def _report_plain(self, adapter: GitHostAdapter, branch: str, base: str) -> None:
        """Print how a person merges on a host with no pull requests.

        Args:
            adapter (GitHostAdapter): The Git host.
            branch (str): The pushed branch.
            base (str): The branch it merges into.
        """
        text = self.NO_PULL_REQUEST_LINE.format(host=adapter.ID, branch=branch, base=base)
        self.console.line(LineKind.INFORMATION, text)
        self.console.line(LineKind.NEXT_STEP, self.MERGE_TITLE)
        for command in self.MERGE_COMMANDS:
            self.console.write(command.format(base=base, branch=branch))
        self.logger.debug("The host %s has no pull requests, a person merges %s.", adapter.ID, branch)

    def _automerge_refused(self, pull: PullRequest, error: SEGitHostRefusedError) -> SEPublicationAutomergeRefused:
        """Build the error of a pull request that will not merge by itself.

        Args:
            pull (PullRequest): The pull request.
            error (SEGitHostRefusedError): The refusal of the host.

        Returns:
            SEPublicationAutomergeRefused: The error to raise.
        """
        return SEPublicationAutomergeRefused(
            f"{self.NO_AUTOMERGE_LINE.format(address=pull.address)} "  # noqa: E501
            f"{error.cause}",
            error.action,
        )

    async def _push(self, adapter: GitHostAdapter, branch: str) -> bool:
        """Push the branch.

        Args:
            adapter (GitHostAdapter): The Git host.
            branch (str): The branch.

        Returns:
            bool: ``False`` when the host could not push and said what to do instead.

        Raises:
            SEPublicationBranchRefused: If the host reserves the branch.
            SEPublicationPushFailed: If the push fails.
        """
        try:
            pushed = await asyncio.to_thread(adapter.push_branch, branch)
        except SEGitHostReservedError as error:
            self.logger.error("The host refuses to push the branch %s.", branch)
            raise SEPublicationBranchRefused(error.cause, error.action) from error
        except (SEGitHostRefusedError, SEGitHostUnreachableError, SEGitHostNotFoundError) as error:
            self.logger.error("The branch %s was not pushed (%s).", branch, type(error).__name__)
            raise SEPublicationPushFailed(error.cause, error.action) from error
        if isinstance(pushed, Degradation):
            self.logger.warning("The host could not push the branch %s.", branch)
            text = self.NOT_PUSHED_LINE.format(reason=pushed.reason, instead=pushed.instead)
            self.console.line(LineKind.WARNING, text)
            return False
        self.logger.info("Pushed the branch %s.", branch)
        return True

    async def _find_or_open(
        self, adapter: GitHostAdapter, branch: str, base: str, title: str, body: str
    ) -> Optional[PullRequest]:
        """Find the open pull request of the branch, or open one.

        Args:
            adapter (GitHostAdapter): The Git host.
            branch (str): The pushed branch.
            base (str): The branch it merges into.
            title (str): The title of a new pull request.
            body (str): The body of a new pull request.

        Returns:
            Optional[PullRequest]: The pull request, ``None`` when the host could not open one.

        Raises:
            SEPublicationPullRequestRefused: If the host refuses or does not answer.
        """
        try:
            found = await asyncio.to_thread(adapter.find_pull_request, branch)
            if isinstance(found, Degradation):
                self._warn(found.reason, found.instead)
            elif found is not None:
                self.logger.debug("The branch %s already has the pull request %d.", branch, found.number)
                return found
            opened = await asyncio.to_thread(adapter.open_pull_request, branch, base, title, body)
        except (SEGitHostRefusedError, SEGitHostUnreachableError) as error:
            self.logger.error("The host gave no pull request for %s (%s).", branch, type(error).__name__)
            raise SEPublicationPullRequestRefused(
                f"The branch {branch} stays pushed, but the host gave no pull request. "  # noqa: E501
                f"{error.cause}",
                error.action,
            ) from error
        if isinstance(opened, Degradation):
            self._warn(opened.reason, opened.instead)
            return None
        self.logger.info("Opened the pull request %d.", opened.number)
        return opened

    async def _label(self, adapter: GitHostAdapter, pull: PullRequest, label: str) -> None:
        """Put the automerge label on the pull request when the host has labels and it lacks it.

        Args:
            adapter (GitHostAdapter): The Git host.
            pull (PullRequest): The pull request.
            label (str): The automerge label.

        Raises:
            SEPublicationAutomergeRefused: If the host refuses to label the pull request.
        """
        if GitHostCapability.LABELS not in adapter.CAPABILITIES or label in pull.labels:
            self.logger.debug("The pull request %d needs no label.", pull.number)
            return
        try:
            ensured = await asyncio.to_thread(adapter.ensure_label, label, self.LABEL_COLOUR)
        except SEGitHostRefusedError as error:
            self._warn(error.cause, error.action)
        else:
            if isinstance(ensured, Degradation):
                self._warn(ensured.reason, ensured.instead)
        try:
            labelled = await asyncio.to_thread(adapter.label_pull_request, pull.number, label)
        except SEGitHostRefusedError as error:
            self.logger.error("The host refused the automerge of the pull request %d.", pull.number)
            raise self._automerge_refused(pull, error) from error
        if isinstance(labelled, Degradation):
            self._warn(labelled.reason, labelled.instead)
            return
        self.logger.info("Labelled the pull request %d.", pull.number)

    async def _automerge(self, adapter: GitHostAdapter, pull: PullRequest) -> None:
        """Turn automerge on where the host has it, and say when nothing will merge the pull request.

        Args:
            adapter (GitHostAdapter): The Git host.
            pull (PullRequest): The pull request.

        Raises:
            SEPublicationAutomergeRefused: If the host refuses the automerge.
        """
        if GitHostCapability.AUTOMERGE in adapter.CAPABILITIES:
            try:
                enabled = await asyncio.to_thread(adapter.enable_automerge, pull.number)
            except SEGitHostRefusedError as error:
                self.logger.error("The host refused the automerge of the pull request %d.", pull.number)
                raise self._automerge_refused(pull, error) from error
            if isinstance(enabled, Degradation):
                self._warn(enabled.reason, enabled.instead)
                return
            self.logger.info("Turned automerge on for the pull request %d.", pull.number)
        elif GitHostCapability.LABELS not in adapter.CAPABILITIES:
            self.logger.warning("The host has neither labels nor automerge.")
            self.console.line(LineKind.WARNING, self.NO_AUTOMERGE_LINE.format(address=pull.address))

    ############################
    # Publicly Exposed Methods #
    ############################

    async def publish(self) -> int:
        """Push the current branch and open its pull request with the automerge label.

        Returns:
            int: ``0`` on success, and when the host cannot do a step and says what to do instead.

        Raises:
            SEBoardConfigRefused: If ``harness.yaml`` cannot be used.
            SEBoardModuleOff: If the board module is off.
            SEPublicationBodyUnreadable: If the body file cannot be read.
            SEPublicationBranchRefused: If the branch cannot be published.
            SEPublicationPushFailed: If the push fails.
            SEPublicationCredentialMissing: If the host credential is missing or refused after the push.
            SEPublicationPullRequestRefused: If the host refuses or does not answer the pull request call.
            SEPublicationAutomergeRefused: If the pull request exists but cannot be set to merge by itself.
        """
        config = self.harness()
        body = self._body()
        rule = PublicationBranch(self.root, config.git, self.git)
        branch = await rule.current()
        rule.check(branch)
        base = rule.base(branch)
        title = (self.title or "").strip() or branch
        adapter = self.host if self.host else AdapterLookup().git_host(config, GitCaller.AGENT)
        label = self.AUTOMERGE_LABEL if config.git.automerge_label is None else config.git.automerge_label
        if not await self._push(adapter, branch):
            return ExitCode.SUCCESS
        self.console.line(LineKind.INFORMATION, self.BRANCH_LINE.format(branch=branch))
        self.console.line(LineKind.INFORMATION, self.BASE_LINE.format(base=base))
        if GitHostCapability.PULL_REQUESTS not in adapter.CAPABILITIES:
            self._report_plain(adapter, branch, base)
            return ExitCode.SUCCESS
        try:
            pull = await self._find_or_open(adapter, branch, base, title, body)
            if pull is None:
                return ExitCode.SUCCESS
            await self._label(adapter, pull, label)
            await self._automerge(adapter, pull)
        except (SEGitHostUnauthorizedError, SECredentialError) as error:
            self.logger.error("The credential cannot be used (%s).", type(error).__name__)
            raise SEPublicationCredentialMissing(
                f"The branch {branch} is pushed, but the pull request could not be opened.",
                f"Run hscaffold credentials set {adapter.ID}.",
            ) from error
        self.console.line(LineKind.DONE, self.ADDRESS_LINE.format(address=pull.address))
        self.logger.info("Published the branch %s.", branch)
        return ExitCode.SUCCESS
