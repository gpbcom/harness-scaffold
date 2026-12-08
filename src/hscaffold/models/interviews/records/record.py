from __future__ import annotations

# Standard library imports
from datetime import date, datetime
from typing import List, Optional

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator, model_validator

# First-party imports
from hscaffold.models.interviews.answers.answer import InterviewAnswer
from hscaffold.models.interviews.answers.enums import AnswerState
from hscaffold.models.interviews.records.enums import RecordStatus
from hscaffold.models.interviews.records.exceptions import (
    SEInterviewRecordDuplicateTopic,
    SEInterviewRecordInvalidAiTool,
    SEInterviewRecordInvalidCatalogueVersion,
    SEInterviewRecordInvalidProjectName,
    SEInterviewRecordInvalidStarted,
    SEInterviewRecordInvalidStatus,
    SEInterviewRecordInvalidTopics,
)
from hscaffold.models.interviews.topics.enums import TopicState
from hscaffold.models.interviews.topics.topic import InterviewTopic


class InterviewRecord(BaseModel):
    """The record of one interview: its topics and their answers.

    Attributes:
        model_config (ConfigDict): Forbids extra keys, freezes the model, validates the defaults, and reads and
            writes the keys in kebab-case (D38).
        project_name (str): The name of the project interviewed.
        status (RecordStatus): The status of the record.
        catalogue_version (str): The version of the topic catalogue the interview follows.
        started (date): The date the interview started.
        ai_tool (str): The AI tool that ran the interview.
        topics (List[InterviewTopic]): The topics of the interview.
    """

    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        validate_default=True,
        alias_generator=lambda name: name.replace("_", "-"),
        validate_by_alias=True,
        validate_by_name=True,
        serialize_by_alias=True,
    )

    project_name: str = Field(description="The name of the project interviewed.")
    status: RecordStatus = Field(default=RecordStatus.DRAFT, description="The status of the record.")
    catalogue_version: str = Field(description="The version of the topic catalogue the interview follows.")
    started: date = Field(description="The date the interview started.")
    ai_tool: str = Field(description="The AI tool that ran the interview.")
    topics: List[InterviewTopic] = Field(default=[], description="The topics of the interview.")

    @field_validator("project_name", mode="before")
    def validate_project_name(cls, value: JsonValue) -> str:
        """Check that ``project_name`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped text.

        Raises:
            SEInterviewRecordInvalidProjectName: If the value is no string or is empty.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SEInterviewRecordInvalidProjectName(
                f"Invalid project_name: {value!r}.", "Must be a non-empty string."
            )
        return text

    @field_validator("status", mode="before")
    def validate_status(cls, value: JsonValue) -> RecordStatus:
        """Check that ``status`` is a RecordStatus or its value, and turn ``None`` into the default.

        Args:
            value (JsonValue): The raw input.

        Returns:
            RecordStatus: The member.

        Raises:
            SEInterviewRecordInvalidStatus: If the value is no RecordStatus.
        """
        if value is None:
            return RecordStatus.DRAFT
        if isinstance(value, RecordStatus):
            return value
        allowed = [member.value for member in RecordStatus]
        text = value.strip() if isinstance(value, str) else None
        if text in allowed:
            return RecordStatus(text)
        raise SEInterviewRecordInvalidStatus(f"Invalid status: {value!r}.", f"Must be one of {', '.join(allowed)}.")

    @field_validator("catalogue_version", mode="before")
    def validate_catalogue_version(cls, value: JsonValue) -> str:
        """Check that ``catalogue_version`` is a non-empty string or an integer, and make it a string.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped version.

        Raises:
            SEInterviewRecordInvalidCatalogueVersion: If the value is a bool, is empty or is no string or integer.
        """
        if isinstance(value, int) and not isinstance(value, bool):
            return str(value)
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SEInterviewRecordInvalidCatalogueVersion(
                f"Invalid catalogue_version: {value!r}.", "Must be a non-empty string or an integer."
            )
        return text

    @field_validator("started", mode="before")
    def validate_started(cls, value: JsonValue) -> date:
        """Check that ``started`` is a date or an ISO 8601 date string.

        Args:
            value (JsonValue): The raw input.

        Returns:
            date: The date.

        Raises:
            SEInterviewRecordInvalidStarted: If the value is a datetime, no date or no ISO 8601 date string.
        """
        if isinstance(value, datetime):
            raise SEInterviewRecordInvalidStarted(f"Invalid started: {value!r}.", "Must be a date, not a datetime.")
        if isinstance(value, date):
            return value
        if isinstance(value, str):
            try:
                return date.fromisoformat(value.strip())
            except ValueError as error:
                raise SEInterviewRecordInvalidStarted(
                    f"Invalid started: {value!r}.", "Must be an ISO 8601 date."
                ) from error
        raise SEInterviewRecordInvalidStarted(
            f"Invalid started: {value!r}.", "Must be a date or an ISO 8601 date string."
        )

    @field_validator("ai_tool", mode="before")
    def validate_ai_tool(cls, value: JsonValue) -> str:
        """Check that ``ai_tool`` is a non-empty string and strip it.

        Args:
            value (JsonValue): The raw input.

        Returns:
            str: The stripped text.

        Raises:
            SEInterviewRecordInvalidAiTool: If the value is no string or is empty.
        """
        text = value.strip() if isinstance(value, str) else ""
        if not text:
            raise SEInterviewRecordInvalidAiTool(f"Invalid ai_tool: {value!r}.", "Must be a non-empty string.")
        return text

    @field_validator("topics", mode="before")
    def validate_topics(cls, value: JsonValue) -> JsonValue:
        """Check that ``topics`` is a list, and turn ``None`` into the default.

        Args:
            value (JsonValue): The raw input.

        Returns:
            JsonValue: The list, unchanged, or an empty list.

        Raises:
            SEInterviewRecordInvalidTopics: If the value is no list.
        """
        if value is None:
            return []
        if not isinstance(value, list):
            raise SEInterviewRecordInvalidTopics(f"Invalid topics: {value!r}.", "Must be a list of topics.")
        return value

    @model_validator(mode="after")
    def validate_unique_topics(self) -> InterviewRecord:  # noqa: N804
        """Check that no two topics share one id.

        Returns:
            InterviewRecord: The record, unchanged.

        Raises:
            SEInterviewRecordDuplicateTopic: If two topics have the same ``id``.
        """
        seen = set()
        for item in self.topics:
            if item.id in seen:
                raise SEInterviewRecordDuplicateTopic(
                    f"Invalid topics[].id: {item.id!r} is listed twice.", "Must list each topic once."
                )
            seen.add(item.id)
        return self

    ############################
    # Publicly Exposed Methods #
    ############################

    @property
    def decisions(self) -> List[InterviewTopic]:
        """Give the answered topics.

        Returns:
            List[InterviewTopic]: The topics in the ``answered`` state, sorted by id.
        """
        return sorted((item for item in self.topics if item.state == TopicState.ANSWERED), key=lambda item: item.id)

    @property
    def proposals(self) -> List[InterviewAnswer]:
        """Give the answers still proposed.

        Returns:
            List[InterviewAnswer]: Every ``proposed`` answer, in topic order.
        """
        return [answer for item in self.topics for answer in item.answers if answer.state == AnswerState.PROPOSED]

    @property
    def open_topics(self) -> List[InterviewTopic]:
        """Give the topics left open.

        Returns:
            List[InterviewTopic]: The topics in the ``open`` state, sorted by id.
        """
        return sorted((item for item in self.topics if item.state == TopicState.OPEN), key=lambda item: item.id)

    @property
    def not_applicable_topics(self) -> List[InterviewTopic]:
        """Give the topics that do not apply.

        Returns:
            List[InterviewTopic]: The topics in the ``not-applicable`` state, sorted by id.
        """
        return sorted(
            (item for item in self.topics if item.state == TopicState.NOT_APPLICABLE), key=lambda item: item.id
        )

    def topic(self, topic_id: str) -> Optional[InterviewTopic]:
        """Find one topic.

        Args:
            topic_id (str): The id to look for.

        Returns:
            Optional[InterviewTopic]: The topic whose id equals ``topic_id`` exactly, or ``None``.
        """
        for item in self.topics:
            if item.id == topic_id:
                return item
        return None
