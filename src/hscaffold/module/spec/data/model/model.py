from __future__ import annotations

# Standard library imports
from datetime import date
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional, Tuple

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.runnable.asynchronous import AsyncRunnable
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.prompt.choice.choice import ChoicePrompt
from hscaffold.model.module.lifecycle.root.roots import ScopeRoots
from hscaffold.model.module.setup.interview.record.record import InterviewRecord
from hscaffold.model.module.spec.data.model.draft.draft import DataModelDraft
from hscaffold.model.module.spec.data.model.entity.entity import DataEntity
from hscaffold.model.module.spec.data.model.enums import EntityVerdict, StorageGateState
from hscaffold.module.setup.interview.record.record import InterviewRecordFile
from hscaffold.module.spec.data.model.agent.agent import DataModelAgent
from hscaffold.module.spec.data.model.draft.draft import DataModelDrafting
from hscaffold.module.spec.data.model.exception import SEDataModelPageRefused
from hscaffold.module.spec.data.model.gate.gate import StorageGate
from hscaffold.module.spec.data.model.page.page import DataModelPages
from hscaffold.module.spec.data.model.record.record import DataModelRecord
from hscaffold.module.spec.data.model.review.review import DataModelReview


class DataModelFlow(AsyncRunnable):
    """Lead the person from the confirmation to the approved entity pages (UC-F11-09, BR-F11-09).

    Attributes:
        CONFIRM_KEYS (ClassVar[Tuple[str, ...]]): The answers that say complete, ask storage now and wait, the first
            being the default.
        NOW_TEXT (ClassVar[str]): The line printed when storage is asked now.
        NOTHING_TEXT (ClassVar[str]): The line printed when no entity is approved.
        WROTE_TEXT (ClassVar[str]): The line printed for each page written.
        ANSWER_FROM (ClassVar[str]): What can answer the question.
        roots (ScopeRoots): The folders of the project and of the user.
        agent (DataModelAgent): The agent that drafts.
        owner (str): The owner of the entity pages, such as ``F11``.
        person (str): The person who answers.
        folder (Optional[str]): The specifications folder, the default one when ``None``.
        today (date): The date written with the answers.
        console (TerminalConsole): The console to write and read through.
        given (Optional[DataModelDraft]): The person's own model, which the agent only checks.
        exit_code (Optional[ExitCode]): The result of ``run``, ``None`` until it has succeeded.
        logger (Logger): The logger of the flow.

    Notes:
        - **No entity is written before the person approves it**, in the record or as a page.
        - **No answer's text is ever logged.**
        - A confirmation or a lift of the gate is the person's own answer, and is kept when a later step fails.
    """

    CONFIRM_KEYS: ClassVar[Tuple[str, ...]] = ("c", "n", "w")
    NOW_TEXT: ClassVar[str] = "Storage is asked now: answer TT-34 and TT-35 by hand."
    NOTHING_TEXT: ClassVar[str] = "No entity was approved, so nothing was written."
    WROTE_TEXT: ClassVar[str] = "Wrote {path}."
    ANSWER_FROM: ClassVar[str] = "a terminal"

    def __init__(
        self,
        roots: ScopeRoots,
        agent: DataModelAgent,
        owner: str,
        person: str,
        folder: Optional[str] = None,
        today: Optional[date] = None,
        console: Optional[TerminalConsole] = None,
        given: Optional[DataModelDraft] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the flow.

        Args:
            roots (ScopeRoots): The folders of the project and of the user.
            agent (DataModelAgent): The agent that drafts.
            owner (str): The owner of the entity pages.
            person (str): The person who answers.
            folder (Optional[str]): The specifications folder, the default one when ``None``.
            today (Optional[date]): The date written with the answers, the current day when ``None``.
            console (Optional[TerminalConsole]): The console, a new one when ``None``.
            given (Optional[DataModelDraft]): The person's own model, ``None`` for none.
            logger (Optional[Logger]): Logger to use, a module logger when ``None``.
        """
        super().__init__()
        self.roots = roots
        self.agent = agent
        self.owner = owner
        self.person = person
        self.folder = folder
        self.today = today if today else date.today()
        self.console = console if console else TerminalConsole()
        self.given = given
        self.exit_code: Optional[ExitCode] = None
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _confirmed(self, record: InterviewRecord, path: Path) -> Optional[InterviewRecord]:
        """Ask whether the personas and the entities are complete, when only that is missing.

        Args:
            record (InterviewRecord): The record.
            path (Path): The file of the record.

        Returns:
            Optional[InterviewRecord]: The record to draft from, ``None`` when the person asks storage now or waits.

        Raises:
            SETerminalNonInteractiveError: When there is no terminal to ask on.
        """
        gate = StorageGate()
        waiting = gate.state(record) == StorageGateState.WAITING
        if not waiting or gate.missing(record) != [StorageGate.CONFIRMATION]:
            self.logger.debug("There is no confirmation to ask for.")
            return record
        complete, now, _ = self.CONFIRM_KEYS
        prompt = ChoicePrompt(
            self.console, StorageGate.QUESTION, self.ANSWER_FROM, list(self.CONFIRM_KEYS), default=complete
        )
        answer = prompt.ask()
        if answer == complete:
            confirmed = gate.confirm(record, self.person, self.today)
            InterviewRecordFile().write(path, confirmed)
            self.logger.info("Confirmed the personas and the entities.")
            return confirmed
        if answer == now:
            InterviewRecordFile().write(path, gate.lift(record, self.person, self.today))
            self.console.write(self.NOW_TEXT)
            self.logger.info("Lifted the storage gate.")
            return None
        self.logger.info("The person waits, nothing was written.")
        return None

    def _write(self, record: InterviewRecord, path: Path, approved: List[DataEntity]) -> None:
        """Record the approved entities, then write their pages.

        Args:
            record (InterviewRecord): The record.
            path (Path): The file of the record.
            approved (List[DataEntity]): The approved entities.

        Raises:
            SEDataModelPageRefused: When the creation of the pages is refused, the record being put back.
        """
        files = InterviewRecordFile()
        files.write(path, DataModelRecord().write(record, approved, self.person, self.today))
        try:
            pages = DataModelPages(self.roots, self.folder).write(approved, self.owner)
        except SEDataModelPageRefused:
            files.write(path, record)
            self.logger.error("The pages are refused, so the record was put back.")
            raise
        for page in pages:
            self.console.write(self.WROTE_TEXT.format(path=page))
        self.logger.info("Wrote the data model of %d entities.", len(approved))

    async def _approved(self, record: InterviewRecord, draft: DataModelDraft) -> List[DataEntity]:
        """Review a draft, redrafting the changed entities once.

        Args:
            record (InterviewRecord): The record.
            draft (DataModelDraft): The first draft.

        Returns:
            List[DataEntity]: The approved entities.

        Raises:
            SEDataModelAgentFailed: If the AI tool call fails.
            SETerminalNonInteractiveError: When there is no terminal to ask on.

        Notes:
            - An entity already approved or rejected is not asked again when the redraft returns it.
            - A second change counts as a rejection.
        """
        review = DataModelReview(self.console)
        verdicts = review.verdicts(draft)
        approved = list(review.approved(draft, verdicts).entities)
        changed = [
            entity for entity, verdict in zip(draft.entities, verdicts, strict=True) if verdict == EntityVerdict.CHANGED
        ]
        if not changed:
            self.logger.debug("No entity to redraft.")
            return approved
        settled = {
            entity.name.casefold()
            for entity, verdict in zip(draft.entities, verdicts, strict=True)
            if verdict != EntityVerdict.CHANGED
        }
        again = await DataModelDrafting(self.agent).draft(record, DataModelDraft(entities=changed))
        redrafted = DataModelDraft(entities=[item for item in again.entities if item.name.casefold() not in settled])
        approved.extend(review.approved(redrafted, review.verdicts(redrafted)).entities)
        self.logger.info("Redrafted %d changed entities.", len(changed))
        return approved

    ############################
    # Publicly Exposed Methods #
    ############################

    async def initialize(self) -> None:
        """Acquire nothing: each step reads what it needs."""

    async def run(self) -> None:
        """Confirm, draft, review and write the data model, then set ``exit_code``.

        Raises:
            SEDataModelNotConfirmed: If the personas and the entities are not confirmed complete.
            SEDataModelAgentFailed: If the AI tool call fails.
            SEDataModelPageRefused: If the creation of the pages is refused.
            SETerminalNonInteractiveError: When there is no terminal to ask on.
        """
        path = self.roots.project / InterviewRecordFile.RECORD_PATH
        record = self._confirmed(InterviewRecordFile().read(path), path)
        if record is None:
            self.logger.debug("The flow stops before the draft.")
        else:
            draft = await DataModelDrafting(self.agent).draft(record, self.given)
            approved = await self._approved(record, draft)
            if approved:
                self._write(record, path, approved)
            else:
                self.console.write(self.NOTHING_TEXT)
                self.logger.info("No entity was approved, nothing was written.")
        self.exit_code = ExitCode.SUCCESS

    async def close(self) -> None:
        """Release nothing: nothing is held between the steps."""
