from __future__ import annotations

# Standard library imports
from datetime import date
from typing import List, Optional

# First-party imports
from hscaffold.model.module.setup.interview.answer.answer import InterviewAnswer
from hscaffold.model.module.setup.interview.answer.enums import AnswerState
from hscaffold.model.module.setup.interview.record.enums import RecordStatus
from hscaffold.model.module.setup.interview.record.record import InterviewRecord
from hscaffold.model.module.setup.interview.record.topic.enums import InterviewPart, TopicState
from hscaffold.model.module.setup.interview.record.topic.topic import InterviewTopic
from hscaffold.model.module.spec.data.model.draft.draft import DataModelDraft
from hscaffold.model.module.spec.data.model.entity.entity import DataEntity
from hscaffold.model.module.spec.data.model.field.field import DataField
from hscaffold.model.module.spec.data.model.relation.relation import DataRelation


class DataModelSamples:
    """Builds sample records and drafts for the data model tests.

    Attributes:
        DAY (date): The date of every sample answer.
        ENTITIES_TEXT (str): The answer of FT-11, which names Customer and Order, and not Invoice.
    """

    DAY = date(2026, 12, 1)
    ENTITIES_TEXT = "The entities are Customer and Order, and the rule for reorders."

    def answer(self, topic: str, number: int, state: AnswerState, text: str = "text") -> InterviewAnswer:
        """Build one answer.

        Args:
            topic (str): The topic id.
            number (int): The answer's number.
            state (AnswerState): Its state.
            text (str): Its text, when the state needs one.

        Returns:
            InterviewAnswer: The answer.
        """
        if state == AnswerState.ANSWERED:
            return InterviewAnswer(
                id=f"{topic}.{number}",
                question="A question?",
                answer=text,
                state=state,
                given_by="ana",
                on=self.DAY,
            )
        return InterviewAnswer(
            id=f"{topic}.{number}", question="A question?", state=state, on=self.DAY, reason="Not yet."
        )

    def topic(self, topic_id: str, answered: bool, text: str = "text") -> InterviewTopic:
        """Build one topic, answered or pending.

        Args:
            topic_id (str): The topic id.
            answered (bool): True for one answered answer.
            text (str): The text of the answer.

        Returns:
            InterviewTopic: The topic.
        """
        if answered:
            return InterviewTopic(
                id=topic_id,
                title=topic_id,
                part=InterviewPart.FUNCTIONAL,
                state=TopicState.ANSWERED,
                answers=[self.answer(topic_id, 1, AnswerState.ANSWERED, text)],
            )
        return InterviewTopic(
            id=topic_id,
            title=topic_id,
            part=InterviewPart.FUNCTIONAL,
            state=TopicState.PENDING,
            answers=[self.answer(topic_id, 1, AnswerState.OPEN)],
        )

    def gate_answer(self) -> InterviewAnswer:
        """Build the answer StorageGate writes when the person confirms.

        Returns:
            InterviewAnswer: The answered TT-35 answer with the complete option.
        """
        return InterviewAnswer(
            id="TT-35.1",
            question="Are the personas and the entities complete?",
            answer="complete",
            option="complete",
            state=AnswerState.ANSWERED,
            given_by="ana",
            on=self.DAY,
        )

    def record(
        self,
        personas: bool = True,
        entities: bool = True,
        confirmed: bool = True,
        storage: bool = True,
        extra: Optional[List[InterviewAnswer]] = None,
    ) -> InterviewRecord:
        """Build a record with FT-06, FT-11, TT-34 and, when asked, TT-35.

        Args:
            personas (bool): True when FT-06 is answered.
            entities (bool): True when FT-11 is answered, naming Customer and Order.
            confirmed (bool): True when TT-35 holds the gate answer.
            storage (bool): True when the record has a TT-35 topic.
            extra (Optional[List[InterviewAnswer]]): More answers of TT-35, after the gate answer.

        Returns:
            InterviewRecord: The record.
        """
        topics = [
            self.topic("FT-06", personas, "The persona is a clerk."),
            self.topic("FT-11", entities, self.ENTITIES_TEXT),
            self.topic("TT-34", False),
        ]
        if storage:
            answers: List[InterviewAnswer] = [self.gate_answer()] if confirmed else []
            answers = answers + list(extra or [])
            topics.append(
                InterviewTopic(
                    id="TT-35",
                    title="Data model",
                    part=InterviewPart.TECHNICAL,
                    state=TopicState.PENDING,
                    answers=answers or [self.answer("TT-35", 1, AnswerState.OPEN)],
                )
            )
        return InterviewRecord(
            project_name="demo",
            status=RecordStatus.DRAFT,
            catalogue_version="1",
            started=self.DAY,
            ai_tool="claude",
            topics=topics,
        )

    def draft(self) -> DataModelDraft:
        """Build a draft of Customer, Order and Invoice, each with its fields, relations, states and invariants.

        Returns:
            DataModelDraft: The draft, whose entities are all known.
        """
        return DataModelDraft(
            entities=[
                DataEntity(
                    name="Customer",
                    fields=[DataField(name="id", type="uuid"), DataField(name="email", type="text")],
                    relations=[DataRelation(target="Order", description="places")],
                    states=["active", "closed"],
                    invariants=["The email is unique."],
                ),
                DataEntity(name="Order", fields=[DataField(name="total", type="decimal")]),
                DataEntity(name="Invoice", fields=[DataField(name="number", type="text")]),
            ]
        )
