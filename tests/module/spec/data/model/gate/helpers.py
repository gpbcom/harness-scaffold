from __future__ import annotations

from datetime import date
from typing import List, Optional, Sequence

from hscaffold.model.module.setup.interview.answer.answer import InterviewAnswer
from hscaffold.model.module.setup.interview.answer.enums import AnswerState
from hscaffold.model.module.setup.interview.record.record import InterviewRecord
from hscaffold.model.module.setup.interview.record.topic.enums import InterviewPart, TopicState
from hscaffold.model.module.setup.interview.record.topic.topic import InterviewTopic

DAY = date(2026, 12, 3)
LATER = date(2026, 12, 10)

COMPLETE = "complete"
NOW = "ask-storage-now"


def an_answer(topic_id: str, number: int, option: Optional[str] = None) -> InterviewAnswer:
    """Build one answered answer of a topic, with an option when given."""
    return InterviewAnswer(
        id=f"{topic_id}.{number}",
        question="A question?",
        answer="An answer.",
        option=option,
        state=AnswerState.ANSWERED,
        given_by="Ana",
        on=DAY,
    )


def a_topic(topic_id: str, state: TopicState, options: Sequence[Optional[str]] = ()) -> InterviewTopic:
    """Build one topic in a state, with one answer per option given."""
    part = InterviewPart.FUNCTIONAL if topic_id.startswith("FT") else InterviewPart.TECHNICAL
    reason = "Not needed here." if state in (TopicState.NOT_APPLICABLE, TopicState.OPEN) else None
    answers = [an_answer(topic_id, number, option) for number, option in enumerate(options, start=1)]
    return InterviewTopic(
        id=topic_id, title=f"Topic {topic_id}", part=part, state=state, reason=reason, answers=answers
    )


def a_record(
    personas: Optional[TopicState] = TopicState.ANSWERED,
    entities: Optional[TopicState] = TopicState.ANSWERED,
    gate: Sequence[Optional[str]] = (),
    storage: TopicState = TopicState.PENDING,
    with_gate_topic: bool = True,
) -> InterviewRecord:
    """Build a record of FT-01, FT-06, FT-11, TT-01, TT-34 and TT-35, a None state leaving a topic out.

    The gate answers are the options given to TT-35, oldest first.
    """
    topics: List[InterviewTopic] = [a_topic("FT-01", TopicState.ANSWERED)]
    if personas is not None:
        topics.append(a_topic("FT-06", personas, ["admin"] if personas == TopicState.ANSWERED else []))
    if entities is not None:
        topics.append(a_topic("FT-11", entities, ["invoice"] if entities == TopicState.ANSWERED else []))
    topics.append(a_topic("TT-01", TopicState.PENDING))
    topics.append(a_topic("TT-34", storage))
    if with_gate_topic:
        topics.append(a_topic("TT-35", storage, gate))
    return InterviewRecord(
        project_name="acme-api",
        catalogue_version="1",
        started=DAY,
        ai_tool="claude-code",
        topics=topics,
    )


def topic_of(record: InterviewRecord, topic_id: str) -> InterviewTopic:
    """Find one topic of a record."""
    return next(topic for topic in record.topics if topic.id == topic_id)
