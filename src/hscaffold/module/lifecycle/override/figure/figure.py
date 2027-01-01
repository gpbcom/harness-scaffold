from __future__ import annotations

# Standard library imports
from datetime import datetime
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional, Sequence, Tuple

# First-party imports
from hscaffold.engine.orchestrator.run.journal.exception import SEJournalUnreadable
from hscaffold.engine.orchestrator.run.journal.journal import JournalRecorder
from hscaffold.model.engine.orchestrator.run.journal.journal import RunJournal
from hscaffold.model.engine.orchestrator.run.shaping.enums import ShapingInputKind
from hscaffold.model.module.lifecycle.override.figure.figure import ProposalFigures
from hscaffold.model.module.lifecycle.override.side.side import FigureSide
from hscaffold.module.rule.efficiency.fact.fact import PhaseFactsReader


class OverrideFigures:
    """The figures of the tickets an override shaped, beside the others of the same period (UC-F3-10).

    Attributes:
        SHAPING_KINDS (ClassVar[Tuple[ShapingInputKind, ...]]): The kinds of shaping input an override is one of.
        root (Path): The root of the project.
        git_dir (Path): The Git folder that holds the run journals.
        facts (PhaseFactsReader): The reader of the tokens and cost of a ticket.
        logger (Logger): The logger of the class.

    Notes:
        - The class writes nothing.
        - **Only ticket IDs and numbers leave the class.**
        - The same period runs from the earliest start to the latest end of the shaped tickets' steps.
        - The step records hold no rework round nor review finding, so both stay not known.
    """

    SHAPING_KINDS: ClassVar[Tuple[ShapingInputKind, ...]] = (
        ShapingInputKind.OVERRIDE,
        ShapingInputKind.PERSONAL_VARIANT,
    )

    def __init__(
        self,
        root: Path,
        git_dir: Optional[Path] = None,
        facts: Optional[PhaseFactsReader] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the reader of the figures of a project.

        Args:
            root (Path): The root of the project.
            git_dir (Optional[Path]): The Git folder of the run journals, ``.git`` below ``root`` when ``None``.
            facts (Optional[PhaseFactsReader]): The reader of ticket facts, one of ``root`` when ``None``.
            logger (Optional[Logger]): The logger to use, a module logger when ``None``.
        """
        self.root = root
        self.git_dir = git_dir if git_dir else root / ".git"
        self.facts = facts if facts else PhaseFactsReader(root)
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def journals(self) -> List[RunJournal]:
        """Read every run journal of the project.

        Returns:
            List[RunJournal]: The readable journals, sorted by ticket.
        """
        folder = self.git_dir / JournalRecorder.FOLDER_NAME
        tickets = sorted(item.name for item in folder.iterdir() if item.is_dir()) if folder.is_dir() else []
        found: List[RunJournal] = []
        for ticket in tickets:
            try:
                journal = JournalRecorder(self.git_dir, ticket).journal()
            except SEJournalUnreadable as error:
                self.logger.warning("Skipped the unreadable journal of %s: %s.", ticket, type(error).__name__)
                continue
            if journal is not None:
                found.append(journal)
        self.logger.debug("Read %d run journals.", len(found))
        return found

    def shaped_by(self, journal: RunJournal, hash: str) -> bool:
        """Tell whether an override shaped a step of a ticket.

        Args:
            journal (RunJournal): The journal of the ticket.
            hash (str): The hash of the override.

        Returns:
            bool: ``True`` when a task records the hash among its overrides or personal variants.
        """
        return any(
            item.kind in self.SHAPING_KINDS and item.hash == hash
            for task in journal.tasks
            if task.shaping is not None
            for item in task.shaping.inputs
        )

    def period(self, journals: Sequence[RunJournal]) -> Optional[Tuple[datetime, datetime]]:
        """Give the period the steps of some tickets cover.

        Args:
            journals (Sequence[RunJournal]): The journals of the tickets.

        Returns:
            Optional[Tuple[datetime, datetime]]: The earliest start and the latest end, ``None`` without both.
        """
        started = [task.started for journal in journals for task in journal.tasks if task.started is not None]
        ended = [task.ended for journal in journals for task in journal.tasks if task.ended is not None]
        self.logger.debug("Found %d starts and %d ends.", len(started), len(ended))
        return (min(started), max(ended)) if started and ended else None

    def side(self, journals: Sequence[RunJournal]) -> FigureSide:
        """Measure one side of a proposal.

        Args:
            journals (Sequence[RunJournal]): The journals of the tickets of the side.

        Returns:
            FigureSide: The ticket IDs and their sums, a figure no ticket knows staying ``None``.

        Raises:
            SECallJournalUnreadable: If the call journal cannot be read.
        """
        durations = [
            (task.ended - task.started).total_seconds()
            for journal in journals
            for task in journal.tasks
            if task.started is not None and task.ended is not None
        ]
        facts = [self.facts.ticket(journal.ticket, False) for journal in journals]
        tokens = [
            sum(entry.count for group in item.tokens for entry in group.counts)
            for item in facts
            if item.tokens is not None
        ]
        costs = [item.cost for item in facts if item.cost is not None]
        self.logger.debug("Measured a side of %d tickets.", len(facts))
        return FigureSide.model_validate(
            {
                "tickets": [journal.ticket for journal in journals],
                "time_s": int(sum(durations)) if durations else None,
                "tokens": sum(tokens) if tokens else None,
                "cost": sum(costs) if costs else None,
            }
        )

    def figures(self, hash: str) -> ProposalFigures:
        """Set the tickets an override shaped against the others of the same period.

        Args:
            hash (str): The hash of the override.

        Returns:
            ProposalFigures: Both sides, empty when the override shaped no ticket.

        Raises:
            SECallJournalUnreadable: If the call journal cannot be read.
        """
        journals = self.journals()
        shaped = [journal for journal in journals if self.shaped_by(journal, hash)]
        period = self.period(shaped)
        others: List[RunJournal] = []
        if period is not None:
            first, last = period
            others = [
                journal
                for journal in journals
                if journal not in shaped
                and any(task.started is not None and first <= task.started <= last for task in journal.tasks)
            ]
        self.logger.info("Found %d shaped tickets and %d others of the period.", len(shaped), len(others))
        return ProposalFigures(shaped=self.side(shaped), others=self.side(others))
