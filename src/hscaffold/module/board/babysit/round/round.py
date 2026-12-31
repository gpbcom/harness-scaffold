from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Sequence, Set, Tuple, Union, cast

# First-party imports
from hscaffold.model.core.config.board.watch.watch import BoardWatchConfig
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.module.board.watch.enums import CommentOutcome, CommentVerdict, GateDecision, RoundGate
from hscaffold.model.module.board.watch.round.round import FixRound
from hscaffold.model.module.board.watch.watch import PullRequestWatch
from hscaffold.model.module.qa.commit.enums import CommitVerdictReason
from hscaffold.model.module.qa.commit.verdict.verdict import CommitVerdict
from hscaffold.module.board.babysit.answer.answer import RoundAnswers
from hscaffold.module.board.babysit.approval.approval import RoundApproval
from hscaffold.module.board.babysit.bound.bound import FixDiffMeasure
from hscaffold.module.board.babysit.build.build import FixBuild
from hscaffold.module.board.babysit.clean.clean import RoundWorktrees
from hscaffold.module.board.babysit.exception import (
    SEBabysitBranchMoved,
    SEBabysitPullRequestClosed,
    SEBabysitPushFailed,
)
from hscaffold.module.board.babysit.gate.gate import TicketGates
from hscaffold.module.board.babysit.notice.notice import RoundNotices
from hscaffold.module.board.babysit.plan.writer.writer import FixPlanWriter
from hscaffold.module.board.babysit.push.push import RoundPush
from hscaffold.module.board.babysit.qa.qa import RoundQa
from hscaffold.module.board.watch.exception import SEWatchFileUnreadable
from hscaffold.module.board.watch.store.store import PullRequestWatchFile
from hscaffold.module.ticket.exception import SETicketError


class FixRounds:
    """Moves the fix rounds of the watched pull requests from gate to gate (UC-F6-09, BR-F6-09).

    Attributes:
        DECLINED (ClassVar[str]): The reason of a comment whose round the person declined.
        QA_NEEDED (ClassVar[str]): The reason of a round that stops for want of a QA fleet.
        QA_FAILED (ClassVar[str]): The reason of a round whose fix the QA fleet does not pass.
        NO_FINDING (ClassVar[str]): What stands for no new finding.
        MOVED (ClassVar[str]): The reason of a round built again because the branch moved.
        STOPPED_LINE (ClassVar[str]): The report line of a stopped round.
        HELD_LINE (ClassVar[str]): The report line of a round whose push waits.
        OPEN_OUTCOMES (ClassVar[Tuple[CommentOutcome, ...]]): The outcomes a round can still move forward.
        PUSHED_OUTCOMES (ClassVar[Tuple[CommentOutcome, ...]]): The outcomes of a comment whose fix is pushed.
        BUILT_GATES (ClassVar[Tuple[RoundGate, ...]]): The gates of a round whose fix is built and not yet pushed.
        root (Path): The main checkout.
        store (PullRequestWatchFile): The watch files.
        gates (TicketGates): The person's gates of a ticket.
        writer (FixPlanWriter): Gives the files of a round.
        build (FixBuild): Builds the fixes.
        measure (FixDiffMeasure): Measures the diff of the fixes.
        qa (RoundQa): The QA fleet.
        pusher (RoundPush): Pushes the fixes.
        answers (RoundAnswers): Answers the comments.
        approval (RoundApproval): Asks the person.
        notices (RoundNotices): Tells the person.
        worktrees (RoundWorktrees): Removes the worktrees of a round.
        held (Set[int]): The pull requests whose round the next advance leaves as it is.
        logger (Logger): The logger of the rounds.

    Notes:
        - **The outcome of a comment only moves forward** (E-F6-04): a comment edited during a round is pending again,
          so the round leaves it to the next one.
        - **A fix is pushed once**: the watch is written as soon as the push is made.
        - **Tests are not counted against the bounds** of a fix, but they are pushed with it.
        - **No approval is given here** without the person's answer (REQ-T08-04).
    """

    DECLINED: ClassVar[str] = "The person declined the fix round."
    QA_NEEDED: ClassVar[str] = "The QA fleet is needed: set up modules.qa and qa.build-environment."
    QA_FAILED: ClassVar[str] = "The QA fleet did not pass the fix ({reason}), run {run}, new findings: {findings}."
    NO_FINDING: ClassVar[str] = "none"
    MOVED: ClassVar[str] = "The branch moved since the round read it, so the fix is built again."
    STOPPED_LINE: ClassVar[str] = "#{number} stopped: {reason}"
    HELD_LINE: ClassVar[str] = "#{number} held: {reason}"
    OPEN_OUTCOMES: ClassVar[Tuple[CommentOutcome, ...]] = (CommentOutcome.PLANNED, CommentOutcome.FIXED)
    PUSHED_OUTCOMES: ClassVar[Tuple[CommentOutcome, ...]] = (CommentOutcome.PUSHED, CommentOutcome.ANSWERED)
    BUILT_GATES: ClassVar[Tuple[RoundGate, ...]] = (RoundGate.QA_FLEET, RoundGate.CODE_REVIEW, RoundGate.PUSHING)

    def __init__(
        self,
        root: Path,
        store: PullRequestWatchFile,
        gates: TicketGates,
        writer: FixPlanWriter,
        build: FixBuild,
        measure: FixDiffMeasure,
        qa: RoundQa,
        pusher: RoundPush,
        answers: RoundAnswers,
        approval: RoundApproval,
        notices: RoundNotices,
        worktrees: RoundWorktrees,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the rounds.

        Args:
            root (Path): The main checkout.
            store (PullRequestWatchFile): The watch files.
            gates (TicketGates): The person's gates of a ticket.
            writer (FixPlanWriter): Gives the files of a round.
            build (FixBuild): Builds the fixes.
            measure (FixDiffMeasure): Measures the diff of the fixes.
            qa (RoundQa): The QA fleet.
            pusher (RoundPush): Pushes the fixes.
            answers (RoundAnswers): Answers the comments.
            approval (RoundApproval): Asks the person.
            notices (RoundNotices): Tells the person.
            worktrees (RoundWorktrees): Removes the worktrees of a round.
            logger (Optional[Logger]): The logger to use, a module logger when ``None``.
        """
        self.root = root
        self.store = store
        self.gates = gates
        self.writer = writer
        self.build = build
        self.measure = measure
        self.qa = qa
        self.pusher = pusher
        self.answers = answers
        self.approval = approval
        self.notices = notices
        self.worktrees = worktrees
        self.held: Set[int] = set()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _round(self, watch: PullRequestWatch) -> FixRound:
        """Give the round of a watch that has one.

        Args:
            watch (PullRequestWatch): A watch with a round.

        Returns:
            FixRound: The round.
        """
        return cast(FixRound, watch.round)

    def _ticket(self, watch: PullRequestWatch) -> str:
        """Give the ticket of a watch that has one.

        Args:
            watch (PullRequestWatch): A watch with a ticket.

        Returns:
            str: The ticket ID.
        """
        return cast(str, watch.ticket)

    def _at(self, watches: Dict[int, PullRequestWatch], gate: RoundGate) -> List[PullRequestWatch]:
        """List the watches whose round stands at a gate.

        Args:
            watches (Dict[int, PullRequestWatch]): The watches by number.
            gate (RoundGate): The gate.

        Returns:
            List[PullRequestWatch]: Those watches.
        """
        return [watch for watch in watches.values() if watch.round is not None and watch.round.gate is gate]

    def _moved(
        self,
        watch: PullRequestWatch,
        gate: RoundGate,
        reason: Optional[str] = None,
        qa_run: Optional[str] = None,
    ) -> PullRequestWatch:
        """Move the round of a watch to a gate and write the watch.

        Args:
            watch (PullRequestWatch): The watch.
            gate (RoundGate): Where the round now stands.
            reason (Optional[str]): Why it stands there.
            qa_run (Optional[str]): The run of the QA fleet, the one of the round when ``None``.

        Returns:
            PullRequestWatch: The written watch.
        """
        opened = self._round(watch)
        update = {"gate": gate, "reason": reason, "qa_run": qa_run if qa_run else opened.qa_run}
        moved = watch.model_copy(update={"round": opened.model_copy(update=update)})
        self.store.write(moved)
        self.logger.info("The round of pull request %d is at %s.", watch.number, gate.value)
        return moved

    def _is_pushed(self, watch: PullRequestWatch) -> bool:
        """Tell whether the fix of the round of a watch is pushed.

        Args:
            watch (PullRequestWatch): A watch with a round.

        Returns:
            bool: Whether a comment of the round says so.
        """
        names = self._round(watch).comments
        pushed = any(c.id in names and c.outcome in self.PUSHED_OUTCOMES for c in watch.comments)
        self.logger.debug("The fix of pull request %d is pushed: %s.", watch.number, pushed)
        return pushed

    def _marked(
        self, watch: PullRequestWatch, update: Dict[str, Union[CommentOutcome, CommentVerdict, str]]
    ) -> PullRequestWatch:
        """Change the comments of the round that can still move forward.

        Args:
            watch (PullRequestWatch): A watch with a round.
            update (Dict[str, Union[CommentOutcome, CommentVerdict, str]]): The fields to change.

        Returns:
            PullRequestWatch: The watch, not written.
        """
        names = self._round(watch).comments
        comments = [
            comment.model_copy(update=update)
            if comment.id in names and comment.outcome in self.OPEN_OUTCOMES
            else comment
            for comment in watch.comments
        ]
        self.logger.debug("Marked the comments of the round of pull request %d.", watch.number)
        return watch.model_copy(update={"comments": comments})

    def _cleared(self, watch: PullRequestWatch) -> None:
        """Remove the round of a watch and write the watch.

        Args:
            watch (PullRequestWatch): The watch.
        """
        self.store.write(watch.model_copy(update={"round": None}))
        self.logger.info("Cleared the round of pull request %d.", watch.number)

    def _stopped(
        self,
        watch: PullRequestWatch,
        reason: str,
        lines: List[str],
        verdict: Optional[CommentVerdict] = None,
        qa_run: Optional[str] = None,
    ) -> PullRequestWatch:
        """Stop a round and report its comments to the person.

        Args:
            watch (PullRequestWatch): A watch with a round.
            reason (str): Why the round stops.
            lines (List[str]): The report lines, completed.
            verdict (Optional[CommentVerdict]): The new verdict of the comments, unchanged when ``None``.
            qa_run (Optional[str]): The run of the QA fleet.

        Returns:
            PullRequestWatch: The written watch.
        """
        update: Dict[str, Union[CommentOutcome, CommentVerdict, str]] = {
            "outcome": CommentOutcome.REPORTED,
            "reason": reason,
        }
        if verdict is not None:
            update["verdict"] = verdict
        lines.append(self.STOPPED_LINE.format(number=watch.number, reason=reason))
        self.logger.warning("The round of pull request %d stops.", watch.number)
        return self._moved(self._marked(watch, update), RoundGate.STOPPED, reason, qa_run)

    def _declined(self, watch: PullRequestWatch) -> None:
        """Decline the comments of a round and clear it.

        Args:
            watch (PullRequestWatch): A watch with a round.
        """
        update: Dict[str, Union[CommentOutcome, CommentVerdict, str]] = {
            "outcome": CommentOutcome.DECLINED,
            "reason": self.DECLINED,
        }
        self.logger.info("The person declined the round of pull request %d.", watch.number)
        self._cleared(self._marked(watch, update))

    def _asked(self, gate: RoundGate, waiting: List[PullRequestWatch]) -> List[Tuple[PullRequestWatch, GateDecision]]:
        """Ask the person once about every round that waits at a gate.

        Args:
            gate (RoundGate): The gate.
            waiting (List[PullRequestWatch]): The watches that wait there.

        Returns:
            List[Tuple[PullRequestWatch, GateDecision]]: Each watch with the decision about it.
        """
        if not waiting:
            self.logger.debug("Nothing to ask at %s.", gate.value)
            return []
        decisions = {answer.number: answer.decision for answer in self.approval.ask(gate, waiting)}
        self.logger.info("Asked about %d rounds at %s.", len(waiting), gate.value)
        return [(watch, decisions.get(watch.number, GateDecision.WAITING)) for watch in waiting]

    def _verdict_reason(self, verdict: CommitVerdict) -> str:
        """Say why the QA fleet does not pass a fix.

        Args:
            verdict (CommitVerdict): A verdict that does not pass.

        Returns:
            str: The reason of the stop.
        """
        self.logger.debug("The QA verdict is %s.", verdict.reason.value)
        if verdict.reason is CommitVerdictReason.NOT_SET_UP:
            return self.QA_NEEDED
        return self.QA_FAILED.format(
            reason=verdict.reason.value,
            run=verdict.run_id if verdict.run_id else self.NO_FINDING,
            findings=", ".join(verdict.new_fingerprints) if verdict.new_fingerprints else self.NO_FINDING,
        )

    def _code_files(self, ticket_id: str, round_id: str) -> List[str]:
        """List the files of a round that count against the bounds: all but those of its test-writer tasks.

        Args:
            ticket_id (str): The ticket.
            round_id (str): The id of the round.

        Returns:
            List[str]: The files, sorted, each once.

        Raises:
            SETicketPlanUnreadable: When the plan cannot be read.
        """
        tasks = self.writer.plan(ticket_id).tasks()
        tests = {
            path
            for task in tasks
            if task.agent == "test-writer" and task.title.startswith(round_id)
            for path in task.files
        }
        code = [path for path in self.writer.files(ticket_id, round_id) if path not in tests]
        self.logger.debug("The round %s has %d files that are not tests.", round_id, len(code))
        return code

    def _loaded(self) -> Dict[int, PullRequestWatch]:
        """Read the watches with a round, and clear the rounds an earlier run stopped.

        Returns:
            Dict[int, PullRequestWatch]: The watches with a round left to move, by number.
        """
        watches: Dict[int, PullRequestWatch] = {}
        for watch in self.opened():
            if self._round(watch).gate is RoundGate.STOPPED:
                self._cleared(watch)
            elif watch.number in self.held:
                self.logger.debug("The round of pull request %d is held.", watch.number)
            elif watch.ticket is None:
                self.logger.warning("The round of pull request %d has no ticket.", watch.number)
            else:
                watches[watch.number] = watch
        self.logger.debug("%d rounds to move.", len(watches))
        return watches

    async def _plan_gate(self, watches: Dict[int, PullRequestWatch]) -> None:
        """Start the rounds whose plan is approved, and ask about the others.

        Args:
            watches (Dict[int, PullRequestWatch]): The watches by number, updated.
        """
        waiting: List[PullRequestWatch] = []
        for watch in self._at(watches, RoundGate.PLAN_APPROVAL):
            if self.gates.plan_approved(self._ticket(watch)):
                watches[watch.number] = self._moved(watch, RoundGate.RUNNING)
            else:
                waiting.append(watch)
        for watch, decision in self._asked(RoundGate.PLAN_APPROVAL, waiting):
            match decision:
                case GateDecision.APPROVED:
                    await self.gates.approve_plan(self._ticket(watch))
                    watches[watch.number] = self._moved(watch, RoundGate.RUNNING)
                case GateDecision.DECLINED:
                    self._declined(watches.pop(watch.number))
                case GateDecision.WAITING:
                    self.logger.debug("The plan of pull request %d waits.", watch.number)

    async def _review_gate(self, watches: Dict[int, PullRequestWatch]) -> None:
        """Send to the push the rounds whose code review is done, and ask about the others.

        Args:
            watches (Dict[int, PullRequestWatch]): The watches by number, updated.
        """
        waiting: List[PullRequestWatch] = []
        for watch in self._at(watches, RoundGate.CODE_REVIEW):
            if await self.gates.push_approved(self._ticket(watch)):
                watches[watch.number] = self._moved(watch, RoundGate.PUSHING)
            else:
                waiting.append(watch)
        for watch, decision in self._asked(RoundGate.CODE_REVIEW, waiting):
            match decision:
                case GateDecision.APPROVED:
                    watches[watch.number] = self._moved(watch, RoundGate.PUSHING)
                case GateDecision.DECLINED:
                    self._declined(watches.pop(watch.number))
                case GateDecision.WAITING:
                    self.logger.debug("The code of pull request %d waits for its review.", watch.number)

    async def _run(self, watch: PullRequestWatch, config: HarnessConfig, lines: List[str]) -> PullRequestWatch:
        """Build the fixes of a round and compare their diff with the bounds.

        Args:
            watch (PullRequestWatch): A watch whose round is running.
            config (HarnessConfig): The harness configuration.
            lines (List[str]): The report lines, completed.

        Returns:
            PullRequestWatch: The watch, at the QA fleet or stopped.
        """
        ticket = self._ticket(watch)
        message = await self.build.build(ticket)
        if message is not None:
            return self._stopped(watch, message, lines)
        fixed = self._marked(watch, {"outcome": CommentOutcome.FIXED})
        diff = await self.measure.measure(self._code_files(ticket, self._round(watch).id))
        settings = config.board.effective_watch if config.board else BoardWatchConfig()
        past = self.measure.past(diff, settings)
        if past is not None:
            return self._stopped(fixed, past, lines, CommentVerdict.NOT_SIMPLE)
        self.logger.info("Built the fix of pull request %d.", watch.number)
        return self._moved(fixed, RoundGate.QA_FLEET)

    async def _check(self, watch: PullRequestWatch, config: HarnessConfig, lines: List[str]) -> PullRequestWatch:
        """Have the QA fleet judge the fix of a round.

        Args:
            watch (PullRequestWatch): A watch whose round is at the QA fleet.
            config (HarnessConfig): The harness configuration.
            lines (List[str]): The report lines, completed.

        Returns:
            PullRequestWatch: The watch, at the code review or stopped.
        """
        ticket = self._ticket(watch)
        verdict = await self.qa.verdict(config, watch, ticket)
        if not verdict.passed:
            return self._stopped(watch, self._verdict_reason(verdict), lines, qa_run=verdict.run_id)
        self.gates.await_review(ticket)
        reviewed = self._moved(watch, RoundGate.CODE_REVIEW, qa_run=verdict.run_id)
        await self.notices.fix_to_review(reviewed)
        self.logger.info("The fix of pull request %d waits for its review.", watch.number)
        return reviewed

    async def _work(self, watch: PullRequestWatch, config: HarnessConfig, lines: List[str]) -> PullRequestWatch:
        """Build and check a round as far as the code review.

        Args:
            watch (PullRequestWatch): A watch with a round.
            config (HarnessConfig): The harness configuration.
            lines (List[str]): The report lines, completed.

        Returns:
            PullRequestWatch: The watch where its round now stands.
        """
        self.logger.debug("Working on the round of pull request %d.", watch.number)
        match self._round(watch).gate:
            case RoundGate.RUNNING:
                built = await self._run(watch, config, lines)
                if self._round(built).gate is RoundGate.QA_FLEET:
                    return await self._check(built, config, lines)
                return built
            case RoundGate.QA_FLEET:
                return await self._check(watch, config, lines)
            case RoundGate.PLAN_APPROVAL | RoundGate.CODE_REVIEW | RoundGate.PUSHING | RoundGate.STOPPED:
                return watch

    async def _paths(self, ticket_id: str, round_id: str) -> List[str]:
        """List the paths to push for a round.

        Args:
            ticket_id (str): The ticket.
            round_id (str): The id of the round.

        Returns:
            List[str]: The files of the round that changed, or all of them when none differs from ``HEAD``.

        Notes:
            - The fix-up refuses a path without a change. With no change at all, it looks for the commit it kept.
        """
        files = self.writer.files(ticket_id, round_id)
        changed = (await self.measure.measure(files)).files
        self.logger.debug("%d of the %d files of the round %s changed.", len(changed), len(files), round_id)
        return sorted(changed) if changed else files

    async def _answer(self, watch: PullRequestWatch) -> None:
        """Answer the pushed comments, and clear the round once none waits for its answer.

        Args:
            watch (PullRequestWatch): A watch whose fix is pushed.
        """
        answered = await self.answers.answer(watch)
        names = self._round(answered).comments
        if any(c.id in names and c.outcome is CommentOutcome.PUSHED for c in answered.comments):
            self.store.write(answered)
            self.logger.warning("Some comments of pull request %d still wait for their answer.", watch.number)
            return
        self._cleared(answered)

    async def _push(self, watch: PullRequestWatch, lines: List[str]) -> None:
        """Push the fix of a round, unless it is already pushed, then answer its comments.

        Args:
            watch (PullRequestWatch): A watch whose round is pushing.
            lines (List[str]): The report lines, completed.
        """
        opened = self._round(watch)
        if self._is_pushed(watch):
            self.logger.debug("The fix of pull request %d is already pushed.", watch.number)
            await self._answer(watch)
            return
        ticket = self._ticket(watch)
        try:
            commit = await self.pusher.push(watch, ticket, opened.id, await self._paths(ticket, opened.id))
        except SEBabysitBranchMoved:
            self.logger.warning("The branch of pull request %d moved.", watch.number)
            lines.append(self.HELD_LINE.format(number=watch.number, reason=self.MOVED))
            self._moved(watch, RoundGate.RUNNING, self.MOVED)
            return
        except SEBabysitPullRequestClosed:
            self.logger.warning("The pull request %d is closed: its round is dropped.", watch.number)
            await self.drop(watch)
            self.store.remove(watch.number)
            return
        except (SEBabysitPushFailed, SETicketError) as error:
            self.logger.warning("The push of pull request %d failed: %s.", watch.number, type(error).__name__)
            lines.append(self.HELD_LINE.format(number=watch.number, reason=error.cause))
            self._moved(watch, RoundGate.PUSHING, error.cause)
            return
        pushed = self._marked(watch, {"outcome": CommentOutcome.PUSHED, "fix_sha": commit})
        self.store.write(pushed)
        await self.notices.fix_pushed(pushed, commit)
        self.logger.info("Pushed the fix of pull request %d.", watch.number)
        await self._answer(pushed)

    ############################
    # Publicly Exposed Methods #
    ############################

    def opened(self) -> List[PullRequestWatch]:
        """List the stored watches that have a round.

        Returns:
            List[PullRequestWatch]: The watches, by number. A file that does not load is left out.

        Raises:
            SEWatchFileUnreadable: If the watch folder cannot be listed.
        """
        found: List[PullRequestWatch] = []
        for number in self.store.numbers():
            try:
                watch = self.store.read(number)
            except SEWatchFileUnreadable:
                self.logger.warning("The watch of the pull request %d does not load.", number)
                continue
            if watch is not None and watch.round is not None:
                found.append(watch)
        self.logger.debug("%d watches have a round.", len(found))
        return found

    def set_back(self, before: Sequence[PullRequestWatch]) -> List[str]:
        """Send back to the build the rounds whose branch moved since their fix was built (UC-F6-09, 10a).

        Args:
            before (Sequence[PullRequestWatch]): The watches with a round, as they were before the watch round.

        Returns:
            List[str]: The report lines of those rounds, which the next advance leaves as they are.
        """
        lines: List[str] = []
        heads = {watch.number: watch.head_sha for watch in before}
        for watch in self.opened():
            built = self._round(watch).gate in self.BUILT_GATES and not self._is_pushed(watch)
            if built and watch.number in heads and watch.head_sha != heads[watch.number]:
                self.logger.warning("The branch of pull request %d moved.", watch.number)
                self._moved(watch, RoundGate.RUNNING, self.MOVED)
                self.held.add(watch.number)
                lines.append(self.HELD_LINE.format(number=watch.number, reason=self.MOVED))
        self.logger.debug("Set back %d rounds.", len(lines))
        return lines

    async def drop(self, watch: PullRequestWatch) -> None:
        """Remove the worktrees of a round that is given up.

        Args:
            watch (PullRequestWatch): The watched pull request.
        """
        if watch.round is None or watch.ticket is None:
            self.logger.debug("Pull request %d has no round to drop.", watch.number)
            return
        await self.worktrees.remove(watch.ticket)
        self.logger.info("Dropped the round of pull request %d.", watch.number)

    async def advance(self, config: HarnessConfig) -> List[str]:
        """Move every round as far as the person's gates let it.

        Args:
            config (HarnessConfig): The harness configuration.

        Returns:
            List[str]: The report lines of the rounds that stop or are held.
        """
        lines: List[str] = []
        watches = self._loaded()
        await self._plan_gate(watches)
        for number, watch in list(watches.items()):
            watches[number] = await self._work(watch, config, lines)
        await self._review_gate(watches)
        for watch in self._at(watches, RoundGate.PUSHING):
            await self._push(watch, lines)
        self.held.clear()
        self.logger.info("Advanced %d rounds.", len(watches))
        return lines
