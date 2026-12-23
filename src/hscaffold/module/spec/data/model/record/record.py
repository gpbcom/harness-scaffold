from __future__ import annotations

# Standard library imports
from datetime import date
from logging import Logger, getLogger
from typing import ClassVar, List, Optional, Sequence

# First-party imports
from hscaffold.model.module.setup.interview.answer.answer import InterviewAnswer
from hscaffold.model.module.setup.interview.answer.enums import AnswerState
from hscaffold.model.module.setup.interview.record.record import InterviewRecord
from hscaffold.model.module.setup.interview.record.topic.enums import TopicState
from hscaffold.model.module.setup.interview.record.topic.topic import InterviewTopic
from hscaffold.model.module.spec.data.model.entity.entity import DataEntity
from hscaffold.module.spec.data.model.exception import SEDataModelNotConfirmed


class DataModelRecord:
    """Turns the approved entities into answers of the data model topic of the record.

    Attributes:
        TOPIC (ClassVar[str]): The topic of the data model.
        QUESTION (ClassVar[str]): The question of an entity answer.
        SEPARATOR (ClassVar[str]): What ends the entity name in an answer's text.
        logger (Logger): The logger of the record writer.

    Notes:
        - Records are frozen: ``write`` returns a new record and never changes the one given.
        - **Only the TT-35 topic changes.**
    """

    TOPIC: ClassVar[str] = "TT-35"
    QUESTION: ClassVar[str] = "Approve the data model entity {name}?"
    SEPARATOR: ClassVar[str] = ": "

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the record writer.

        Args:
            logger (Optional[Logger]): The logger to use, or ``None`` for the module's own.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _next_number(self, topic: InterviewTopic) -> int:
        """Find the number of the next answer of the topic.

        Args:
            topic (InterviewTopic): The topic.

        Returns:
            int: One more than the highest number of the topic's answers.
        """
        highest = 0
        self.logger.debug("Numbering the next answer of %s.", topic.id)
        for answer in topic.answers:
            suffix = answer.id.rsplit(".", 1)[-1]
            if suffix.isdigit():
                highest = max(highest, int(suffix))
        return highest + 1

    ############################
    # Publicly Exposed Methods #
    ############################

    def text(self, entity: DataEntity) -> str:
        """Write an entity as the text of an answer.

        Args:
            entity (DataEntity): The entity.

        Returns:
            str: The name, then the fields as name and type, the relations, the states and the invariants, on one line.
        """
        self.logger.debug("Writing the entity %s as text.", entity.name)
        fields = ", ".join(f"{item.name} {item.type}" for item in entity.fields)
        relations = ", ".join(
            f"{item.target} ({item.description})" if item.description else item.target for item in entity.relations
        )
        parts = [
            f"fields {fields}" if fields else "no fields",
            f"relations {relations}" if relations else "no relations",
            f"states {', '.join(entity.states)}" if entity.states else "no states",
            f"invariants {' '.join(entity.invariants)}" if entity.invariants else "no invariants",
        ]
        return entity.name + self.SEPARATOR + "; ".join(parts)

    def name_of(self, text: str) -> Optional[str]:
        """Read the entity name of an answer's text.

        Args:
            text (str): The text.

        Returns:
            Optional[str]: The text before the first separator, or ``None``.
        """
        name, found, _ = text.partition(self.SEPARATOR)
        self.logger.debug("The text %s a name.", "has" if found and name else "has no")
        return name if found and name else None

    def write(self, record: InterviewRecord, entities: Sequence[DataEntity], person: str, on: date) -> InterviewRecord:
        """Add one answer per approved entity to the data model topic.

        Args:
            record (InterviewRecord): The record given.
            entities (Sequence[DataEntity]): The approved entities.
            person (str): The person who approved them.
            on (date): The date of the approval.

        Returns:
            InterviewRecord: A new record.

        Raises:
            SEDataModelNotConfirmed: If the record has no TT-35 topic.
        """
        topic = record.topic(self.TOPIC)
        if topic is None:
            self.logger.error("The record has no topic %s.", self.TOPIC)
            raise SEDataModelNotConfirmed(
                f"Invalid record: no topic {self.TOPIC}.",
                "Must hold the data model topic.",
            )
        answers = list(topic.answers)
        number = self._next_number(topic)
        for entity in entities:
            answers.append(
                InterviewAnswer(
                    id=f"{topic.id}.{number}",
                    question=self.QUESTION.format(name=entity.name),
                    answer=self.text(entity),
                    state=AnswerState.ANSWERED,
                    given_by=person,
                    on=on,
                )
            )
            number += 1
        new_topic = InterviewTopic(
            id=topic.id,
            title=topic.title,
            part=topic.part,
            state=TopicState.ANSWERED if entities else topic.state,
            reason=None if entities else topic.reason,
            answers=answers,
        )
        topics = [new_topic if item.id == topic.id else item for item in record.topics]
        self.logger.info("Recorded %d data model entities.", len(entities))
        return record.model_copy(update={"topics": topics})

    def entities(self, record: InterviewRecord) -> List[str]:
        """List the entities approved in the record.

        Args:
            record (InterviewRecord): The record.

        Returns:
            List[str]: The names of the answered answers written by ``write``, in order and distinct.
        """
        topic = record.topic(self.TOPIC)
        names: List[str] = []
        if topic is None:
            self.logger.debug("The record has no topic %s.", self.TOPIC)
            return names
        for answer in topic.answers:
            name = self.name_of(answer.answer) if answer.state == AnswerState.ANSWERED and answer.answer else None
            if name and answer.question == self.QUESTION.format(name=name) and name not in names:
                names.append(name)
        return names
