from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import ClassVar, List, Optional, Sequence

# First-party imports
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.prompt.choice.choice import ChoicePrompt
from hscaffold.model.module.spec.data.model.draft.draft import DataModelDraft
from hscaffold.model.module.spec.data.model.entity.entity import DataEntity
from hscaffold.model.module.spec.data.model.enums import EntityVerdict


class DataModelReview:
    """The review of a data model draft, entity by entity, on the terminal.

    Attributes:
        APPROVE_KEY (ClassVar[str]): The answer that approves an entity.
        CHANGE_KEY (ClassVar[str]): The answer that asks for a change to an entity.
        REJECT_KEY (ClassVar[str]): The answer that rejects an entity.
        CHOICE_QUESTION (ClassVar[str]): The question asked of each entity.
        PROPOSAL_TEXT (ClassVar[str]): The sentence shown for an entity the record does not name.
        ANSWER_FROM (ClassVar[str]): What can answer the question.
        console (TerminalConsole): The console to write and read through.
        logger (Logger): The logger of the class.

    Notes:
        - The recommended option is offered first and taken by an empty line (BR-F11-04): approve for an entity of the
          record, reject for one it does not name, so that such an entity is never added unless approved.
        - **The text of an entity is never logged.**
    """

    APPROVE_KEY: ClassVar[str] = "a"
    CHANGE_KEY: ClassVar[str] = "c"
    REJECT_KEY: ClassVar[str] = "r"
    CHOICE_QUESTION: ClassVar[str] = "Approve, change or reject this entity"
    PROPOSAL_TEXT: ClassVar[str] = "{name} is not in the record: approve it to add it."
    ANSWER_FROM: ClassVar[str] = "a terminal"

    def __init__(self, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None:
        """Create the review.

        Args:
            console (Optional[TerminalConsole]): The console to use, a new one when ``None``.
            logger (Optional[Logger]): The logger to use, or ``None`` for the module's own.
        """
        self.console = console if console else TerminalConsole()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _show_list(self, title: str, lines: Sequence[str]) -> None:
        """Print a titled list, or ``None`` when it is empty.

        Args:
            title (str): The title of the list.
            lines (Sequence[str]): The items.
        """
        self.console.text(f"{title}:")
        for line in lines or ["None."]:
            self.console.text(f"- {line}")
        self.logger.debug("Printed %d items.", len(lines))

    ############################
    # Publicly Exposed Methods #
    ############################

    def show(self, entity: DataEntity, number: int, count: int) -> None:
        """Print one entity with its fields, relations, states, invariants and questions.

        Args:
            entity (DataEntity): The entity.
            number (int): Its number in the draft, from 1.
            count (int): The number of entities of the draft.
        """
        self.console.text(f"Entity {number} of {count}: {entity.name}")
        if not entity.known:
            self.console.text(self.PROPOSAL_TEXT.format(name=entity.name))
        fields = [
            f"{item.name}: {item.type} ({'required' if item.required else 'optional'})"
            + (f", {item.rule}" if item.rule else "")
            for item in entity.fields
        ]
        relations = [
            f"{item.target}: {item.description}" if item.description else item.target for item in entity.relations
        ]
        self._show_list("Fields", fields)
        self._show_list("Relations", relations)
        self._show_list("States", entity.states)
        self._show_list("Invariants", entity.invariants)
        self._show_list("Questions", entity.questions)
        self.logger.debug("Showed entity %d of %d.", number, count)

    def verdicts(self, draft: DataModelDraft) -> List[EntityVerdict]:
        """Show each entity in turn and ask the person to approve, change or reject it.

        Args:
            draft (DataModelDraft): The draft.

        Returns:
            List[EntityVerdict]: The verdict of each entity, in order.

        Raises:
            SETerminalNonInteractiveError: When there is no terminal to ask on.
        """
        answers = {
            self.APPROVE_KEY: EntityVerdict.APPROVED,
            self.CHANGE_KEY: EntityVerdict.CHANGED,
            self.REJECT_KEY: EntityVerdict.REJECTED,
        }
        verdicts: List[EntityVerdict] = []
        for number, entity in enumerate(draft.entities, start=1):
            self.show(entity, number, len(draft.entities))
            choices = (
                [self.APPROVE_KEY, self.CHANGE_KEY, self.REJECT_KEY]
                if entity.known
                else [self.REJECT_KEY, self.APPROVE_KEY, self.CHANGE_KEY]
            )
            prompt = ChoicePrompt(self.console, self.CHOICE_QUESTION, self.ANSWER_FROM, choices, default=choices[0])
            verdicts.append(answers[prompt.ask()])
        self.logger.info("Reviewed %d entities.", len(verdicts))
        return verdicts

    def approved(self, draft: DataModelDraft, verdicts: Sequence[EntityVerdict]) -> DataModelDraft:
        """Keep the approved entities of a draft.

        Args:
            draft (DataModelDraft): The draft.
            verdicts (Sequence[EntityVerdict]): The verdict of each entity, in order.

        Returns:
            DataModelDraft: A new draft of the approved entities, in order.
        """
        entities = [
            entity
            for entity, verdict in zip(draft.entities, verdicts, strict=True)
            if verdict == EntityVerdict.APPROVED
        ]
        self.logger.info("Kept %d of %d entities.", len(entities), len(draft.entities))
        return DataModelDraft(entities=entities)
