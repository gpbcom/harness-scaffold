from __future__ import annotations

# Standard library imports
from datetime import UTC, datetime
from functools import partial
from logging import Logger, getLogger
from pathlib import Path
from typing import Callable, ClassVar, Dict, List, Optional, Tuple, Union

# First-party imports
from hscaffold.core.credential.exception import SECredentialError
from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.extension.adapter.lookup.lookup import AdapterLookup
from hscaffold.model.core.config.board.watch.watch import BoardWatchConfig
from hscaffold.model.core.config.git.enums import GitHost
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.extension.adapter.git.exception import SEGitHostError, SEGitHostUnauthorizedError
from hscaffold.model.extension.adapter.git.pull.request.request import PullRequest
from hscaffold.model.extension.adapter.git.review.comment.comment import ReviewComment
from hscaffold.model.module.board.watch.catalog.catalog import BoardWatchCatalog
from hscaffold.model.module.board.watch.catalog.enums import WatchReason
from hscaffold.model.module.board.watch.comment.comment import WatchedComment
from hscaffold.model.module.board.watch.enums import CommentOutcome, CommentVerdict
from hscaffold.model.module.board.watch.table.table import WatchTable
from hscaffold.model.module.board.watch.watch import PullRequestWatch
from hscaffold.module.board.branch.ticket.ticket import BranchTicket
from hscaffold.module.board.claim.file.file import ClaimFile
from hscaffold.module.board.flow import BoardFlow
from hscaffold.module.board.watch.catalog.catalog import BoardWatchCatalogSection
from hscaffold.module.board.watch.classifier.classifier import CommentClassifier
from hscaffold.module.board.watch.diff.diff import PullRequestFiles
from hscaffold.module.board.watch.exception import SEWatchFileUnreadable, SEWatchHostUnreachable, SEWatchRoundHeld
from hscaffold.module.board.watch.fix.fix import FixRoundGate
from hscaffold.module.board.watch.fix.wait.wait import PlanApprovalGate
from hscaffold.module.board.watch.host.host import HostReading
from hscaffold.module.board.watch.judge.judge import CommentJudge
from hscaffold.module.board.watch.notice.notice import WatchNotices
from hscaffold.module.board.watch.record.record import CommentRecorder
from hscaffold.module.board.watch.sort.sort import CommentSorter
from hscaffold.module.board.watch.status.status import WatchStatus
from hscaffold.module.board.watch.store.store import PullRequestWatchFile
from hscaffold.module.board.watch.table.table import WatchTablePrinter


class BoardWatch(BoardFlow):
    """The babysitting round of the open pull requests, and their status alone (UC-F6-08).

    Attributes:
        CONFIG_FILE (ClassVar[str]): The configuration file, in the project root.
        PLAIN (ClassVar[str]): The line written when the host is plain Git.
        HELD (ClassVar[str]): The line of a round that is held.
        root (Path): The project root.
        console (TerminalConsole): The console everything is printed through.
        lookup (AdapterLookup): Builds the adapter of the Git host.
        store (PullRequestWatchFile): The watch files.
        classifier (Optional[CommentClassifier]): The classifier, one of the configuration when ``None``.
        gate (FixRoundGate): Opens the fix rounds.
        notices (Optional[WatchNotices]): The notifications, those of the configuration when ``None``.
        catalog(BoardWatchCatalog): The data of the watch.
        files (PullRequestFiles): Reads the files of a diff.
        clock (Callable[[], datetime]): Gives the time of the round, in UTC.
        logger (Logger): The logger of the watch.

    Notes:
        - **No reserved operation of the host is called, and no tracked file changes.**
        - The host is read in full before anything is written, so that a host that fails changes no watch.
        - The host is asked for every comment of a pull request while one of them still has to be judged, since the
          body of a comment is never kept.
        - **No title, body or token is ever logged.**
    """

    PLAIN: ClassVar[str] = "The host is plain Git: there is no pull request to watch."
    HELD: ClassVar[str] = "#{number} held: {cause}"

    def __init__(
        self,
        root: Path,
        console: Optional[TerminalConsole] = None,
        lookup: Optional[AdapterLookup] = None,
        store: Optional[PullRequestWatchFile] = None,
        classifier: Optional[CommentClassifier] = None,
        gate: Optional[FixRoundGate] = None,
        notices: Optional[WatchNotices] = None,
        catalog: Optional[BoardWatchCatalog] = None,
        files: Optional[PullRequestFiles] = None,
        clock: Optional[Callable[[], datetime]] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the watch.

        Args:
            root (Path): The project root.
            console (Optional[TerminalConsole]): The console to use, a new one when ``None``.
            lookup (Optional[AdapterLookup]): The adapter lookup, a new one when ``None``.
            store (Optional[PullRequestWatchFile]): The watch files, those of ``root`` when ``None``.
            classifier (Optional[CommentClassifier]): The classifier, one of the configuration when ``None``.
            gate (Optional[FixRoundGate]): The gate of the rounds, a ``PlanApprovalGate`` when ``None``.
            notices (Optional[WatchNotices]): The notices, those of the configuration when ``None``.
            catalog(Optional[BoardWatchCatalog]): The catalogue, the one of ``app.yaml`` when ``None``.
            files (Optional[PullRequestFiles]): The reader of the diffs, that of ``root`` when ``None``.
            clock (Optional[Callable[[], datetime]]): The clock, the current UTC time when ``None``.
            logger (Optional[Logger]): The logger to use, a module logger when ``None``.
        """
        super().__init__(root, console)
        self.lookup = lookup if lookup else AdapterLookup()
        self.store = store if store else PullRequestWatchFile(root)
        self.classifier = classifier
        self.gate = gate if gate else PlanApprovalGate()
        self.notices = notices
        self.catalog = catalog if catalog else BoardWatchCatalogSection().read()
        self.files = files if files else PullRequestFiles(root)
        self.clock = clock if clock else partial(datetime.now, UTC)
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _stored(self) -> Tuple[Dict[int, PullRequestWatch], List[int]]:
        """Read every watch file.

        Returns:
            Tuple[Dict[int, PullRequestWatch], List[int]]: The watches by number, and the numbers of the files that
            do not load.
        """
        watches: Dict[int, PullRequestWatch] = {}
        broken: List[int] = []
        for number in self.store.numbers():
            try:
                watch = self.store.read(number)
            except SEWatchFileUnreadable:
                self.logger.warning("The watch of the pull request %d does not load.", number)
                broken.append(number)
                continue
            if watch is not None:
                watches[number] = watch
        self.logger.debug("Read %d watches, %d do not load.", len(watches), len(broken))
        return watches, broken

    def _sorter(self, config: HarnessConfig) -> CommentSorter:
        """Build the sorter of the comments' authors.

        Args:
            config (HarnessConfig): The harness configuration.

        Returns:
            CommentSorter: The sorter.
        """
        return CommentSorter(config.team, self._settings(config), self.catalog)

    def _settings(self, config: HarnessConfig) -> BoardWatchConfig:
        """Give the ``board.watch`` settings.

        Args:
            config (HarnessConfig): The harness configuration.

        Returns:
            BoardWatchConfig: The section, or its defaults.
        """
        return config.board.watch if config.board and config.board.watch else BoardWatchConfig()

    def _notices(self, config: HarnessConfig) -> WatchNotices:
        """Give the notices of the watch.

        Args:
            config (HarnessConfig): The harness configuration.

        Returns:
            WatchNotices: The notices given, or those of the configuration.
        """
        if self.notices is None:
            notify = config.orchestrator.notify if config.orchestrator else None
            self.notices = WatchNotices(self.root, config.project.name, notify)
            self.logger.debug("Built the notices of the project.")
        return self.notices

    def _blocker(self, watch: PullRequestWatch, person: Optional[str]) -> Optional[WatchReason]:
        """Say why a pull request gets no fix round.

        Args:
            watch (PullRequestWatch): The watched pull request.
            person (Optional[str]): The id of the person, ``None`` when the account is of no active person.

        Returns:
            Optional[WatchReason]: The reason, ``None`` when it qualifies.
        """
        reason: Optional[WatchReason] = None
        if watch.draft:
            reason = WatchReason.DRAFT
        elif watch.ticket is None:
            reason = WatchReason.NO_TICKET
        else:
            claim = ClaimFile(self.root).read().of(watch.ticket)
            if claim is None or claim.person != person:
                reason = WatchReason.NOT_THE_PERSONS_TICKET
        self.logger.debug("The pull request %d is held by: %s.", watch.number, reason.value if reason else "nothing")
        return reason

    def _newly_reported(self, watch: PullRequestWatch, previous: Optional[PullRequestWatch]) -> List[WatchedComment]:
        """List the comments this round reports for the first time.

        Args:
            watch (PullRequestWatch): The new watch.
            previous (Optional[PullRequestWatch]): The watch of the last round.

        Returns:
            List[WatchedComment]: The reported comments that were not reported with the same body.
        """
        before = {
            (comment.id, comment.body_sha)
            for comment in (previous.comments if previous else [])
            if comment.outcome is CommentOutcome.REPORTED
        }
        found = [
            comment
            for comment in watch.comments
            if comment.outcome is CommentOutcome.REPORTED and (comment.id, comment.body_sha) not in before
        ]
        self.logger.debug("The pull request %d has %d newly reported comments.", watch.number, len(found))
        return found

    def _table(
        self,
        watches: List[PullRequestWatch],
        closed: Optional[List[int]] = None,
        set_aside: Optional[List[str]] = None,
        held: Optional[List[str]] = None,
        reachable: bool = True,
    ) -> WatchTable:
        """Build the table of a round.

        Args:
            watches (List[PullRequestWatch]): The watches.
            closed (Optional[List[int]]): The numbers merged or closed.
            set_aside (Optional[List[str]]): The names of the files set aside.
            held (Optional[List[str]]): The lines of the held rounds.
            reachable (bool): Whether the host answered.

        Returns:
            WatchTable: The table.
        """
        return WatchTable.model_validate(
            {
                "watches": watches,
                "closed": closed or [],
                "set-aside": set_aside or [],
                "held": held or [],
                "reachable": reachable,
            }
        )

    def _refused(self, error: Union[SEGitHostUnauthorizedError, SECredentialError]) -> ExitCode:
        """Tell that the credential is missing or refused.

        Args:
            error (Union[SEGitHostUnauthorizedError, SECredentialError]): The error, which names the credential and
                never holds its value.

        Returns:
            ExitCode: ``ExitCode.FAILURE``.
        """
        self.logger.warning("The host refused the credential: %s.", type(error).__name__)
        self.console.write(f"{error.cause} {error.action}")
        return ExitCode.FAILURE

    def _watched(
        self,
        pull: PullRequest,
        found: List[ReviewComment],
        full: bool,
        previous: Optional[PullRequestWatch],
        recorder: CommentRecorder,
        read_at: datetime,
    ) -> PullRequestWatch:
        """Build the watch of a pull request with its recorded comments.

        Args:
            pull (PullRequest): The pull request.
            found (List[ReviewComment]): The comments read.
            full (bool): Whether every comment was asked for.
            previous (Optional[PullRequestWatch]): The watch of the last round.
            recorder (CommentRecorder): The recorder of the comments.
            read_at (datetime): When the round reads.

        Returns:
            PullRequestWatch: The watch, nothing judged yet.
        """
        watch = WatchStatus().watch(pull, BranchTicket().of_branch(pull.head), previous, read_at)
        self.logger.debug("Recording the comments of the pull request %d.", pull.number)
        return watch.model_copy(update={"comments": recorder.record(watch, found, full)})

    async def _gather(
        self, reading: HostReading, stored: Dict[int, PullRequestWatch], recorder: CommentRecorder
    ) -> List[Tuple[PullRequest, List[ReviewComment], bool]]:
        """Read every open pull request and its new comments.

        Args:
            reading (HostReading): The reader of the host.
            stored (Dict[int, PullRequestWatch]): The watches of the last round.
            recorder (CommentRecorder): Tells which comments still have to be judged.

        Returns:
            List[Tuple[PullRequest, List[ReviewComment], bool]]: Each pull request, its comments and whether every
            comment was asked for.
        """
        gathered: List[Tuple[PullRequest, List[ReviewComment], bool]] = []
        for pull in await reading.pulls():
            previous = stored.get(pull.number)
            since: Optional[datetime] = None
            if previous and not any(recorder.waiting(comment) for comment in previous.comments):
                since = previous.read_at
            gathered.append((pull, await reading.comments(pull.number, since), since is None))
        self.logger.debug("Gathered %d pull requests.", len(gathered))
        return gathered

    async def _round(self, watch: PullRequestWatch, held: List[str]) -> PullRequestWatch:
        """Open a fix round when a comment is pending, none is judged not simple and no round waits.

        Args:
            watch (PullRequestWatch): The judged watch of a pull request that qualifies.
            held (List[str]): The lines of the held rounds, completed.

        Returns:
            PullRequestWatch: The watch, with its new round and planned comments when one opens.

        Notes:
            - A reported comment that is not simple holds every round of its pull request until it is edited.
        """
        pending = [
            comment for comment in watch.comments if comment.allowed and comment.outcome is CommentOutcome.PENDING
        ]
        ready = all(comment.verdict is CommentVerdict.SIMPLE for comment in pending)
        refused = any(comment.allowed and comment.verdict is CommentVerdict.NOT_SIMPLE for comment in watch.comments)
        if watch.round is not None or not pending or not ready or refused:
            self.logger.debug("No fix round for the pull request %d.", watch.number)
            return watch
        ids = [comment.id for comment in pending]
        try:
            opened = await self.gate.open_round(watch, ids)
        except SEWatchRoundHeld as error:
            self.logger.warning("The fix round of the pull request %d is held.", watch.number)
            held.append(self.HELD.format(number=watch.number, cause=error.cause))
            return watch
        comments = [
            comment.model_copy(update={"outcome": CommentOutcome.PLANNED}) if comment.id in ids else comment
            for comment in watch.comments
        ]
        self.logger.info("Planned %d comments of the pull request %d.", len(ids), watch.number)
        return watch.model_copy(update={"comments": comments, "round": opened})

    async def _unreachable(self, config: HarnessConfig, read_at: datetime) -> WatchTable:
        """Notify that the host could not be read and give the last watches.

        Args:
            config (HarnessConfig): The harness configuration.
            read_at (datetime): When the read failed.

        Returns:
            WatchTable: The last watches, marked unreachable.
        """
        await self._notices(config).host_unreachable(read_at)
        self.logger.warning("The host could not be read: the last watches are shown.")
        return self._table(list(self._stored()[0].values()), reachable=False)

    async def _round_of(self, config: HarnessConfig) -> WatchTable:
        """Run the babysitting round, then write the watches and notify.

        Args:
            config (HarnessConfig): The harness configuration, of a host that is not plain Git.

        Returns:
            WatchTable: The table of the round.

        Raises:
            SEWatchHostUnreachable: If the host gives a degraded answer.
            SEGitHostError: If the host cannot be read.
            SECredentialError: If the credential cannot be read.
        """
        read_at = self.clock()
        reading = HostReading(self.lookup.git_host(config))
        sorter = self._sorter(config)
        recorder = CommentRecorder(sorter, self.catalog)
        stored, broken = self._stored()
        person = sorter.person_of(await reading.login())
        gathered = await self._gather(reading, stored, recorder)
        set_aside: List[str] = []
        for number in broken:
            set_aside.append(self.store.path(number).name)
            self.store.set_aside(number)
        closed = sorted(set(stored) - {pull.number for pull, _, _ in gathered})
        for number in closed:
            self.store.remove(number)
        classifier = self.classifier if self.classifier else CommentClassifier(config, self.root)
        judge = CommentJudge(classifier, self.files, self.catalog, self._settings(config).max_comments)
        held: List[str] = []
        watches: List[PullRequestWatch] = []
        for pull, found, full in gathered:
            watch = self._watched(pull, found, full, stored.get(pull.number), recorder, read_at)
            blocker = self._blocker(watch, person.id if person else None)
            if blocker is None:
                judged = await judge.judge(watch, found)
                watch = await self._round(watch.model_copy(update={"comments": judged}), held)
            else:
                watch = watch.model_copy(update={"comments": judge.held(watch.comments, blocker)})
            self.store.write(watch)
            watches.append(watch)
        notices = self._notices(config)
        for watch in watches:
            previous = stored.get(watch.number)
            if watch.round is not None and (previous is None or previous.round != watch.round):
                await notices.plan_waiting(watch)
            await notices.checks_failing(watch)
            await notices.comments_reported(watch, self._newly_reported(watch, previous))
        self.logger.info("Ran the round on %d pull requests.", len(watches))
        return self._table(watches, closed, set_aside, held)

    ############################
    # Publicly Exposed Methods #
    ############################

    async def read(self, refresh: bool = False) -> WatchTable:
        """Give the watches, without writing, classifying or starting anything.

        Args:
            refresh (bool): Whether to read the host, and give the status computed in memory.

        Returns:
            WatchTable: The watches as last written, or as the host gives them. It is marked unreachable, with the
            last watches, when the host cannot be read.

        Raises:
            SEBoardConfigRefused: When ``harness.yaml`` cannot be used.
            SEBoardModuleOff: When the board module is off.
            SEGitHostUnauthorizedError: If the host refuses the credential.
            SECredentialError: If the credential cannot be read.
        """
        config = self.harness() if refresh else None
        stored = self._stored()[0]
        if config is None or config.git.host is GitHost.PLAIN:
            self.logger.debug("Gave %d stored watches.", len(stored))
            return self._table(list(stored.values()))
        read_at = self.clock()
        recorder = CommentRecorder(self._sorter(config), self.catalog)
        try:
            reading = HostReading(self.lookup.git_host(config))
            gathered = await self._gather(reading, stored, recorder)
        except SEGitHostUnauthorizedError:
            self.logger.error("The host refused the credential.")
            raise
        except (SEGitHostError, SEWatchHostUnreachable) as error:
            self.logger.warning("The host could not be read: %s.", type(error).__name__)
            return self._table(list(stored.values()), reachable=False)
        watches = [
            self._watched(pull, found, full, stored.get(pull.number), recorder, read_at)
            for pull, found, full in gathered
        ]
        self.logger.info("Read the status of %d pull requests.", len(watches))
        return self._table(watches)

    async def watch(self, as_json: bool = False) -> ExitCode:
        """Print the status of the open pull requests, and change no watch (alternative flow A1).

        Args:
            as_json (bool): Whether to print JSON.

        Returns:
            ExitCode: ``SUCCESS``, or ``FAILURE`` when the host or its credential cannot be used.

        Raises:
            SEBoardConfigRefused: When ``harness.yaml`` cannot be used.
            SEBoardModuleOff: When the board module is off.
        """
        config = self.harness()
        if config.git.host is GitHost.PLAIN:
            if as_json:
                WatchTablePrinter(self.console).print_json(self._table([]))
            else:
                self.console.write(self.PLAIN)
            self.logger.info("Plain Git has no pull request to watch.")
            return ExitCode.SUCCESS
        try:
            table = await self.read(refresh=True)
        except (SEGitHostUnauthorizedError, SECredentialError) as error:
            return self._refused(error)
        if not table.reachable:
            await self._notices(config).host_unreachable(self.clock())
        printer = WatchTablePrinter(self.console)
        if as_json:
            printer.print_json(table)
        else:
            printer.print_table(table)
        self.logger.info("Showed the status of %d pull requests.", len(table.watches))
        return ExitCode.SUCCESS if table.reachable else ExitCode.FAILURE

    async def babysit(self) -> ExitCode:
        """Run one babysitting round and print its table.

        Returns:
            ExitCode: ``SUCCESS``, or ``FAILURE`` when the host or its credential cannot be used.

        Raises:
            SEBoardConfigRefused: When ``harness.yaml`` cannot be used.
            SEBoardModuleOff: When the board module is off.
        """
        config = self.harness()
        if config.git.host is GitHost.PLAIN:
            self.console.write(self.PLAIN)
            self.logger.info("Plain Git has no pull request to babysit.")
            return ExitCode.SUCCESS
        code = ExitCode.SUCCESS
        try:
            table = await self._round_of(config)
        except (SEGitHostUnauthorizedError, SECredentialError) as error:
            return self._refused(error)
        except (SEGitHostError, SEWatchHostUnreachable) as error:
            self.logger.warning("The round could not read the host: %s.", type(error).__name__)
            table = await self._unreachable(config, self.clock())
            code = ExitCode.FAILURE
        WatchTablePrinter(self.console).print_table(table)
        self.logger.info("Ended the round with the code %d.", code)
        return code
