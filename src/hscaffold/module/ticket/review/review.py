from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import Awaitable, Callable, ClassVar, List, Optional, Tuple

# First-party imports
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.model.engine.orchestrator.pack.enums import ReviewLens
from hscaffold.model.module.ticket.review.answer.answer import ReviewAnswer
from hscaffold.model.module.ticket.review.enums import ReviewMode
from hscaffold.model.module.ticket.review.finding.finding import ReviewFinding
from hscaffold.model.module.ticket.review.record.record import ReviewRecord
from hscaffold.module.ticket.flow import TicketFlow
from hscaffold.module.ticket.progress.progress import TicketProgressFile
from hscaffold.module.ticket.review.agent.agent import ReviewAgent
from hscaffold.module.ticket.review.choice.choice import ReviewLensChoice
from hscaffold.module.ticket.review.diff.diff import ReviewDiff
from hscaffold.module.ticket.review.exception import SETicketReviewBlocked
from hscaffold.module.ticket.review.note.note import ReviewNoteFile
from hscaffold.module.ticket.review.panel.panel import ReviewPanel
from hscaffold.module.ticket.review.record.record import ReviewRecordFile


class TicketReview(TicketFlow):
    """The review of a ticket: one full review, fix rounds and confirm reviews (UC-F5-06, BR-F5-07, REQ-T06-17).

    Attributes:
        FIX_ROUNDS_MAX (ClassVar[int]): The most fix rounds before the run stops.
        FULL_EVENT (ClassVar[str]): The event of a full review.
        CONFIRM_EVENT (ClassVar[str]): The event of a confirm-only review.
        APPROVED_EVENT (ClassVar[str]): The event of an approval.
        STOPPED_EVENT (ClassVar[str]): The event of a stop.
        ticket (str): The ticket.
        own_files (List[str]): The files of the ticket.
        fixer (Callable[[List[ReviewFinding]], Awaitable[List[str]]]): The fix round.
        agent (ReviewAgent): The reviewer call.
        diff (ReviewDiff): The diff reader.
        lenses (ReviewLensChoice): The chooser of the review lenses of the project's workflow pack.
        panel (ReviewPanel): The reviewers of the lenses, run at once.
        logger (Logger): The logger of the review.

    Notes:
        - ``tickets.fix-rounds-max`` is Proposed and not built, so the limit is a constant.
        - **No finding text is logged**, only the ticket, the lenses, the mode and the counts.
        - The full review reads the whole diff of the own files. A confirm review reads only the diff since the tree
          the review before it saw, and ``ReviewRecord.tree`` keeps the tree of the last one, so that a re-run after a
          stop confirms from there.
    """

    FIX_ROUNDS_MAX: ClassVar[int] = 2
    FULL_EVENT: ClassVar[str] = "Review: full review"
    CONFIRM_EVENT: ClassVar[str] = "Review: confirm-only review of {count} blocking findings"
    APPROVED_EVENT: ClassVar[str] = "Review approved: {count} follow-ups"
    STOPPED_EVENT: ClassVar[str] = "Review stopped: {count} blocking findings left"

    def __init__(
        self,
        root: Path,
        ticket_id: str,
        own_files: List[str],
        fixer: Callable[[List[ReviewFinding]], Awaitable[List[str]]],
        console: Optional[TerminalConsole] = None,
        agent: Optional[ReviewAgent] = None,
        diff: Optional[ReviewDiff] = None,
        lenses: Optional[ReviewLensChoice] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the review.

        Args:
            root (Path): The project root.
            ticket_id (str): The ticket.
            own_files (List[str]): The files of the ticket.
            fixer (Callable[[List[ReviewFinding]], Awaitable[List[str]]]): The fix round, given the blocking findings.
            console (Optional[TerminalConsole]): The console, a new one when ``None``.
            agent (Optional[ReviewAgent]): The reviewer call, ``ReviewAgent(root)`` when ``None``.
            diff (Optional[ReviewDiff]): The diff reader, ``ReviewDiff(root)`` when ``None``.
            lenses (Optional[ReviewLensChoice]): The chooser of the lenses, ``ReviewLensChoice()`` when ``None``.
            logger (Optional[Logger]): The logger to use, a module logger when ``None``.
        """
        super().__init__(root, console)
        self.logger = logger if logger else getLogger(__name__)
        self.ticket = ticket_id
        self.own_files = own_files
        self.fixer = fixer
        self.agent = agent if agent else ReviewAgent(root)
        self.diff = diff if diff else ReviewDiff(root)
        self.lenses = lenses if lenses else ReviewLensChoice()
        self.panel = ReviewPanel(self.agent)

    ############################
    # Internal Helpers Methods #
    ############################

    def _merged(self, known: List[ReviewFinding], found: List[ReviewFinding]) -> List[ReviewFinding]:
        """Add the findings not yet known, keeping order.

        Args:
            known (List[ReviewFinding]): The findings already kept.
            found (List[ReviewFinding]): The findings of a review.

        Returns:
            List[ReviewFinding]: The known findings, then the new ones.
        """
        merged = list(known)
        merged.extend(finding for finding in found if finding not in merged)
        self.logger.debug("Kept %d findings.", len(merged))
        return merged

    async def _ask(
        self,
        mode: ReviewMode,
        findings: List[ReviewFinding],
        progress: TicketProgressFile,
        lenses: List[ReviewLens],
        since: Optional[str],
    ) -> Tuple[ReviewAnswer, str]:
        """Ask the reviewers of the lenses once, on the whole diff or on the diff since a tree.

        Args:
            mode (ReviewMode): The mode of the review.
            findings (List[ReviewFinding]): The open blocking findings.
            progress (TicketProgressFile): The progress file, for the assumptions.
            lenses (List[ReviewLens]): The lenses of the review.
            since (Optional[str]): The tree the review before saw, ``None`` to read the whole diff.

        Returns:
            Tuple[ReviewAnswer, str]: The merged verdict and the ID of the Git tree of the own files it saw.

        Notes:
            - The snapshot is taken before the diff is read, so that a change made in between is read again by the
              next confirm review, never missed.
        """
        config = self.harness()
        tree = await self.diff.snapshot(self.own_files)
        if since is None:
            diff = await self.diff.text(self.own_files)
        else:
            diff = await self.diff.since(since, self.own_files)
        self.logger.info("Reviewing %s in %s mode with %d open findings.", self.ticket, mode.value, len(findings))
        answer = await self.panel.verdict(config, self.ticket, mode, diff, progress.assumptions(), findings, lenses)
        return answer, tree

    ############################
    # Publicly Exposed Methods #
    ############################

    async def review(self) -> ReviewRecord:
        """Review the ticket until no blocking finding is left, or stop.

        Returns:
            ReviewRecord: The record of the approved review.

        Raises:
            SETicketIdInvalid: When the ticket ID is not valid.
            SETicketConfigRefused: When ``harness.yaml`` cannot be used.
            SETicketModuleOff: When the tickets module is off.
            SETicketReviewBlocked: When blocking findings are left after ``FIX_ROUNDS_MAX`` fix rounds.
            SETicketReviewFixFailed: When a fix round fails.
            SETicketReviewNoVerdict: When the reviewer of a lens gives no verdict.
            SEWorkflowPackMissing: When there is no workflow pack of the project's name.
            SEWorkflowPackUnreadable: When the workflow pack cannot be read.
            SEWorkflowPackStepKindUnknown: When a step names a kind the engine does not know.
            SEWorkflowPackInvalid: When the workflow pack does not validate or names another pack.
            SEWorkflowPackEngineExcluded: When the workflow pack does not run on the engine.

        Notes:
            - The full review reads the whole diff of the own files.
            - Each confirm review reads only the diff since the tree the review before it saw: the saved record's tree
              on a re-run after a stop, or the whole diff when the record holds none.
        """
        self.ticket = self.ticket_id(self.ticket)
        folder = self.folder(self.ticket)
        records = ReviewRecordFile(folder)
        progress = TicketProgressFile(folder)
        saved = records.read()
        lenses = self.lenses.lenses(self.harness().orchestrator)
        self.logger.info("Reviewing %s through the lenses %s.", self.ticket, ", ".join(lens.value for lens in lenses))
        open_findings = list(saved.blocking) if saved is not None else []
        follow_ups: List[ReviewFinding] = list(saved.follow_ups) if saved is not None else []
        since: Optional[str] = None
        if saved is not None and open_findings:
            since = saved.tree
            mode = ReviewMode.CONFIRM
            progress.add_event(self.CONFIRM_EVENT.format(count=len(open_findings)))
        else:
            mode = ReviewMode.FULL
            progress.add_event(self.FULL_EVENT)
        answer, tree = await self._ask(mode, open_findings, progress, lenses, since)
        blocking = answer.blocking
        follow_ups = self._merged(follow_ups, answer.follow_ups)
        rounds = 0
        while blocking and rounds < self.FIX_ROUNDS_MAX:
            await self.fixer(blocking)
            rounds += 1
            mode = ReviewMode.CONFIRM
            answer, tree = await self._ask(mode, blocking, progress, lenses, tree)
            blocking = answer.blocking
            follow_ups = self._merged(follow_ups, answer.follow_ups)
        record = ReviewRecord(
            ticket=self.ticket,
            mode=mode,
            rounds=rounds,
            tree=tree,
            blocking=blocking,
            follow_ups=follow_ups,
        )
        records.write(record)
        if blocking:
            progress.add_event(self.STOPPED_EVENT.format(count=len(blocking)))
            self.logger.error("The review of %s stopped with %d blocking findings.", self.ticket, len(blocking))
            raise SETicketReviewBlocked(
                f"The review of {self.ticket} left {len(blocking)} blocking findings after {rounds} fix rounds.",
                "Fix them, then run the review again: it confirms only those findings.",
            )
        ReviewNoteFile(folder).write(record)
        progress.add_follow_ups([finding.text for finding in follow_ups])
        progress.add_event(self.APPROVED_EVENT.format(count=len(follow_ups)))
        self.logger.info("The review of %s is approved with %d follow-ups.", self.ticket, len(follow_ups))
        return record
