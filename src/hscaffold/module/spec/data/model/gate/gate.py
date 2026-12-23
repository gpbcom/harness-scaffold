from __future__ import annotations

# Standard library imports
from datetime import date
from logging import Logger, getLogger
from typing import ClassVar, List, Optional, Tuple

# First-party imports
from hscaffold.model.module.setup.interview.answer.answer import InterviewAnswer
from hscaffold.model.module.setup.interview.answer.enums import AnswerState
from hscaffold.model.module.setup.interview.record.record import InterviewRecord
from hscaffold.model.module.setup.interview.record.topic.enums import TopicState
from hscaffold.model.module.setup.interview.record.topic.topic import InterviewTopic
from hscaffold.model.module.spec.data.model.enums import StorageGateState
from hscaffold.module.spec.data.model.exception import SEDataModelNotConfirmed


class StorageGate:
    """Hold the storage topics until the personas and the entities are confirmed complete (BR-F11-09).

    Attributes:
        PERSONAS_TOPIC (ClassVar[str]): The topic of the personas.
        ENTITIES_TOPIC (ClassVar[str]): The topic of the entities.
        STORAGE_TOPICS (ClassVar[Tuple[str, ...]]): The topics the gate holds, the last one carrying its answers.
        QUESTION (ClassVar[str]): The question of a gate answer.
        COMPLETE_OPTION (ClassVar[str]): The option that says both are complete.
        NOW_OPTION (ClassVar[str]): The option that lifts the gate.
        CONFIRMATION (ClassVar[str]): The missing part named when only the confirmation is lacking.
        logger (Logger): The logger of the gate.

    Notes:
        - **The gate never changes FT-06, FT-11 or the state of a storage topic.**
        - **The person can always lift the gate and is never refused.**
        - Records are frozen: each method returns a new record.
    """

    PERSONAS_TOPIC: ClassVar[str] = "FT-06"
    ENTITIES_TOPIC: ClassVar[str] = "FT-11"
    STORAGE_TOPICS: ClassVar[Tuple[str, ...]] = ("TT-34", "TT-35")
    QUESTION: ClassVar[str] = "Are the personas and the entities complete?"
    COMPLETE_OPTION: ClassVar[str] = "complete"
    NOW_OPTION: ClassVar[str] = "ask-storage-now"
    CONFIRMATION: ClassVar[str] = "confirmation"

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the gate.

        Args:
            logger (Optional[Logger]): The logger to use, or ``None`` for the module's own.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _latest_option(self, record: InterviewRecord) -> Optional[str]:
        """Find the option of the latest gate answer.

        Args:
            record (InterviewRecord): The record.

        Returns:
            Optional[str]: The option of the latest gate answer, else ``None``.
        """
        topic = record.topic(self.STORAGE_TOPICS[-1])
        if topic is None:
            self.logger.debug("The record has no gate topic.")
            return None
        latest: Optional[str] = None
        for answer in topic.answers:
            if answer.state == AnswerState.ANSWERED and answer.option in (self.COMPLETE_OPTION, self.NOW_OPTION):
                latest = answer.option
        self.logger.debug("The latest gate option is %s.", latest)
        return latest

    def _next_number(self, topic: InterviewTopic) -> int:
        """Find the number of the next gate answer.

        Args:
            topic (InterviewTopic): The gate topic.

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

    def _add_answer(
        self, record: InterviewRecord, topic: InterviewTopic, option: str, person: str, on: date
    ) -> InterviewRecord:
        """Add one gate answer to the gate topic and return the new record.

        Args:
            record (InterviewRecord): The record given.
            topic (InterviewTopic): The gate topic.
            option (str): The option chosen.
            person (str): The person who chose.
            on (date): The date of the choice.

        Returns:
            InterviewRecord: A new record.
        """
        answer = InterviewAnswer(
            id=f"{topic.id}.{self._next_number(topic)}",
            question=self.QUESTION,
            answer=option,
            option=option,
            state=AnswerState.ANSWERED,
            given_by=person,
            on=on,
        )
        new_topic = InterviewTopic(
            id=topic.id,
            title=topic.title,
            part=topic.part,
            state=topic.state,
            reason=topic.reason,
            answers=[*topic.answers, answer],
        )
        topics = [new_topic if item.id == topic.id else item for item in record.topics]
        self.logger.info("Recorded the gate answer %s.", answer.id)
        return record.model_copy(update={"topics": topics})

    ############################
    # Publicly Exposed Methods #
    ############################

    def state(self, record: InterviewRecord) -> StorageGateState:
        """Find the state of the gate.

        Args:
            record (InterviewRecord): The record.

        Returns:
            StorageGateState: The state of the gate.
        """
        option = self._latest_option(record)
        if option == self.NOW_OPTION:
            self.logger.debug("The gate is lifted.")
            return StorageGateState.LIFTED
        personas = record.topic(self.PERSONAS_TOPIC)
        entities = record.topic(self.ENTITIES_TOPIC)
        if personas is None or entities is None:
            self.logger.debug("The record has no personas or entities topic.")
            return StorageGateState.NOT_APPLICABLE
        if personas.state == TopicState.NOT_APPLICABLE and entities.state == TopicState.NOT_APPLICABLE:
            self.logger.debug("The personas and the entities are not applicable.")
            return StorageGateState.NOT_APPLICABLE
        both = personas.state == TopicState.ANSWERED and entities.state == TopicState.ANSWERED
        if both and option == self.COMPLETE_OPTION:
            return StorageGateState.OPEN
        return StorageGateState.WAITING

    def missing(self, record: InterviewRecord) -> List[str]:
        """List what the gate waits for.

        Args:
            record (InterviewRecord): The record.

        Returns:
            List[str]: The topics not answered, or the confirmation, and nothing unless the gate waits.
        """
        if self.state(record) != StorageGateState.WAITING:
            self.logger.debug("The gate does not wait.")
            return []
        result: List[str] = []
        for topic_id in (self.PERSONAS_TOPIC, self.ENTITIES_TOPIC):
            topic = record.topic(topic_id)
            if topic is None or topic.state != TopicState.ANSWERED:
                result.append(topic_id)
        self.logger.debug("The gate waits for %d parts.", len(result))
        return result if result else [self.CONFIRMATION]

    def holds(self, record: InterviewRecord, topic_id: str) -> bool:
        """Tell whether the gate holds a topic back.

        Args:
            record (InterviewRecord): The record.
            topic_id (str): The topic id.

        Returns:
            bool: ``True`` for a storage topic while the gate waits.
        """
        held = topic_id in self.STORAGE_TOPICS and self.state(record) == StorageGateState.WAITING
        self.logger.debug("The topic %s is %s.", topic_id, "held" if held else "free")
        return held

    def confirm(self, record: InterviewRecord, person: str, on: date) -> InterviewRecord:
        """Record that the personas and the entities are complete.

        Args:
            record (InterviewRecord): The record given.
            person (str): The person who confirms.
            on (date): The date of the confirmation.

        Returns:
            InterviewRecord: A new record.

        Raises:
            SEDataModelNotConfirmed: If a topic is not answered or the record has no gate topic.
        """
        lacking: List[str] = []
        for topic_id in (self.PERSONAS_TOPIC, self.ENTITIES_TOPIC):
            topic = record.topic(topic_id)
            if topic is None or topic.state != TopicState.ANSWERED:
                lacking.append(topic_id)
        gate_topic = record.topic(self.STORAGE_TOPICS[-1])
        if lacking or gate_topic is None:
            named = ", ".join(lacking) if lacking else self.STORAGE_TOPICS[-1]
            self.logger.error("The gate cannot be confirmed: %s.", named)
            raise SEDataModelNotConfirmed(
                f"Cannot confirm the personas and the entities: {named}.",
                "Answer FT-06 and FT-11 first, or ask the storage topics now.",
            )
        return self._add_answer(record, gate_topic, self.COMPLETE_OPTION, person, on)

    def lift(self, record: InterviewRecord, person: str, on: date) -> InterviewRecord:
        """Lift the gate so the storage topics are asked now.

        Args:
            record (InterviewRecord): The record given.
            person (str): The person who lifts it.
            on (date): The date.

        Returns:
            InterviewRecord: A new record, the record itself when it has no gate topic.
        """
        gate_topic = record.topic(self.STORAGE_TOPICS[-1])
        if gate_topic is None:
            self.logger.debug("The record has no gate topic to lift.")
            return record
        return self._add_answer(record, gate_topic, self.NOW_OPTION, person, on)
