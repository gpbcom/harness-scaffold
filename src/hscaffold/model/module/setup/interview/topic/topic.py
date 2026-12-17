from __future__ import annotations

# Standard library imports
import re
from typing import ClassVar, FrozenSet, List, Optional

# Third-party imports
from pydantic import Field, JsonValue, field_validator, model_validator

# First-party imports
from hscaffold.model.module.setup.interview.model import InterviewModel
from hscaffold.model.module.setup.interview.topic.condition.condition import TopicCondition
from hscaffold.model.module.setup.interview.topic.enums import PageKind, TopicGroup, TopicPart
from hscaffold.model.module.setup.interview.topic.exception import (
    SETopicInvalidBecomes,
    SETopicInvalidCondition,
    SETopicInvalidGroup,
    SETopicInvalidId,
    SETopicInvalidPart,
    SETopicInvalidQuestions,
    SETopicInvalidSets,
    SETopicInvalidTitle,
)
from hscaffold.model.module.setup.interview.topic.question.question import TopicQuestion


class Topic(InterviewModel):
    """One topic of the question catalogue (E-F11-03): its questions, what they set and the pages they become.

    Attributes:
        TITLE_MAX (ClassVar[int]): The most characters a title holds.
        HARNESS_KEYS (ClassVar[FrozenSet[str]]): The top-level keys of harness.yaml that an answer can set.
        id (str): The ID of the topic, such as ``TT-29``.
        part (TopicPart): The part of the catalogue.
        group (Optional[TopicGroup]): The group of a technical topic, None for a functional one.
        title (str): The title.
        condition (str): When the topic is asked.
        questions (List[TopicQuestion]): The questions, at least one.
        sets (List[str]): The keys of harness.yaml the answers set.
        becomes (List[PageKind]): The kinds of page the answers become.
    """

    TITLE_MAX: ClassVar[int] = 80
    HARNESS_KEYS: ClassVar[FrozenSet[str]] = frozenset(
        {
            "ai-tools",
            "board",
            "git",
            "gui",
            "languages",
            "modules",
            "orchestrator",
            "project",
            "project-management",
            "qa",
            "release",
            "rules",
            "specs",
            "team",
            "tickets",
        }
    )

    id: str = Field(description="The ID of the topic.")
    part: TopicPart = Field(description="The part of the catalogue.")
    group: Optional[TopicGroup] = Field(default=None, description="The group of a technical topic.")
    title: str = Field(description="The title.")
    condition: str = Field(description="When the topic is asked.")
    questions: List[TopicQuestion] = Field(description="The questions of the topic.")
    sets: List[str] = Field(default_factory=list, description="The keys of harness.yaml the answers set.")
    becomes: List[PageKind] = Field(description="The kinds of page the answers become.")

    @field_validator("id", mode="before")
    def validate_id(cls, value: JsonValue) -> str:
        """Check the ID.

        Args:
            value (JsonValue): The raw ID.

        Returns:
            str: The ID.

        Raises:
            SETopicInvalidId: If it is not a topic ID.
        """
        if isinstance(value, str) and TopicCondition.TOPIC_ID.match(value):
            return value
        raise SETopicInvalidId(f"Invalid id: {value!r}.", "Must look like TT-29 or FT-06.")

    @field_validator("part", mode="before")
    def validate_part(cls, value: JsonValue) -> TopicPart:
        """Check the part.

        Args:
            value (JsonValue): A ``TopicPart`` or its exact value.

        Returns:
            TopicPart: The part.

        Raises:
            SETopicInvalidPart: If it is not a part.
        """
        if isinstance(value, TopicPart):
            return value
        if isinstance(value, str) and value in {part.value for part in TopicPart}:
            return TopicPart(value)
        raise SETopicInvalidPart(
            f"Invalid part: {value!r}.",
            f"Must be one of: {', '.join(part.value for part in TopicPart)}.",
        )

    @field_validator("group", mode="before")
    def validate_group(cls, value: JsonValue) -> Optional[TopicGroup]:
        """Check the group.

        Args:
            value (JsonValue): None, a ``TopicGroup`` or its exact value.

        Returns:
            Optional[TopicGroup]: The group, or None.

        Raises:
            SETopicInvalidGroup: If it is not a group.
        """
        if value is None:
            return None
        if isinstance(value, TopicGroup):
            return value
        if isinstance(value, str) and value in {group.value for group in TopicGroup}:
            return TopicGroup(value)
        raise SETopicInvalidGroup(
            f"Invalid group: {value!r}.",
            f"Must be one of: {', '.join(group.value for group in TopicGroup)}.",
        )

    @field_validator("title", mode="before")
    def validate_title(cls, value: JsonValue) -> str:
        """Check the title.

        Args:
            value (JsonValue): The raw title.

        Returns:
            str: The stripped title.

        Raises:
            SETopicInvalidTitle: If it is not a string of 1 to 80 characters.
        """
        if isinstance(value, str) and 1 <= len(value.strip()) <= Topic.TITLE_MAX:
            return value.strip()
        raise SETopicInvalidTitle(
            f"Invalid title: {value!r}.",
            f"Must be a text of 1 to {Topic.TITLE_MAX} characters.",
        )

    @field_validator("condition", mode="before")
    def validate_condition(cls, value: JsonValue) -> str:
        """Check the condition.

        Args:
            value (JsonValue): The raw condition.

        Returns:
            str: The stripped condition.

        Raises:
            SETopicInvalidCondition: If it is not a valid condition.
        """
        if isinstance(value, str) and TopicCondition.is_valid(value):
            return value.strip()
        raise SETopicInvalidCondition(
            f"Invalid condition: {value!r}.",
            "Must be terms such as always, gui, existing, module:qa, language:rust or answer:FT-06, "
            "joined by and or or.",
        )

    @field_validator("questions", mode="before")
    def validate_questions(cls, value: JsonValue) -> JsonValue:
        """Check that the questions are a list of at least one.

        Args:
            value (JsonValue): The raw questions.

        Returns:
            JsonValue: The list, whose items the model then validates.

        Raises:
            SETopicInvalidQuestions: If it is not a list of at least one question.
        """
        if isinstance(value, list) and value:
            return value
        raise SETopicInvalidQuestions(f"Invalid questions: {value!r}.", "Must be a list of at least one question.")

    @field_validator("sets", mode="before")
    def validate_sets(cls, value: JsonValue) -> List[str]:
        """Check the keys of harness.yaml that the answers set.

        Args:
            value (JsonValue): The raw keys.

        Returns:
            List[str]: The keys, or an empty list for None.

        Raises:
            SETopicInvalidSets: If a key is empty, unknown or repeated.
        """
        if value is None:
            return []
        if (
            isinstance(value, list)
            and all(isinstance(key, str) and key.strip() for key in value)
            and len(set(value)) == len(value)
            and all(re.split(r"[.\[]", str(key).strip())[0] in Topic.HARNESS_KEYS for key in value)
        ):
            return [str(key).strip() for key in value]
        raise SETopicInvalidSets(
            f"Invalid sets: {value!r}.",
            "Must be a list of distinct keys of harness.yaml, each starting with one of its top-level keys.",
        )

    @field_validator("becomes", mode="before")
    def validate_becomes(cls, value: JsonValue) -> List[PageKind]:
        """Check the kinds of page.

        Args:
            value (JsonValue): The raw kinds, as ``PageKind`` values or members.

        Returns:
            List[PageKind]: The kinds.

        Raises:
            SETopicInvalidBecomes: If the list is empty, or holds an unknown or a repeated kind.
        """
        kinds = {kind.value for kind in PageKind}
        if (
            isinstance(value, list)
            and value
            and all(isinstance(kind, str) and kind in kinds for kind in value)
            and len(set(value)) == len(value)
        ):
            return [PageKind(str(kind)) for kind in value]
        raise SETopicInvalidBecomes(
            f"Invalid becomes: {value!r}.",
            f"Must be a list of distinct kinds among: {', '.join(sorted(kinds))}.",
        )

    @model_validator(mode="after")
    def validate_topic(self) -> Topic:  # noqa: N804
        """Check the rules that span several fields.

        Returns:
            Topic: The model.

        Raises:
            SETopicInvalidPart: If the ID prefix does not match the part.
            SETopicInvalidGroup: If a technical topic has no group, or a functional one has one.
            SETopicInvalidQuestions: If a question does not belong to the topic, or an ID is repeated.
        """
        functional = self.id.startswith("FT-")
        if functional != (self.part is TopicPart.FUNCTIONAL):
            raise SETopicInvalidPart(
                f"Invalid part: {self.part.value!r}.",
                "Must be functional for an FT topic and technical for a TT topic.",
            )
        if functional != (self.group is None):
            raise SETopicInvalidGroup(
                f"Invalid group: {self.group!r}.",
                "Must be set for a technical topic and left out of a functional one.",
            )
        ids = [question.id for question in self.questions]
        if len(set(ids)) != len(ids) or any(not question_id.startswith(f"{self.id}.") for question_id in ids):
            raise SETopicInvalidQuestions(
                f"Invalid questions: {ids!r}.",
                f"Must have distinct IDs that start with {self.id}.",
            )
        return self

    ############################
    # Publicly Exposed Methods #
    ############################

    def question(self, question_id: str) -> Optional[TopicQuestion]:
        """Find one question.

        Args:
            question_id (str): The ID of the question.

        Returns:
            Optional[TopicQuestion]: The question of that ID, or None.
        """
        return next((question for question in self.questions if question.id == question_id), None)
