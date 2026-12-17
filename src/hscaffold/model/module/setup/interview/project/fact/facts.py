from __future__ import annotations

# Standard library imports
from typing import List

# Third-party imports
from pydantic import Field, JsonValue, field_validator

# First-party imports
from hscaffold.model.module.setup.interview.model import InterviewModel
from hscaffold.model.module.setup.interview.project.fact.exception import (
    SEProjectFactsInvalidExisting,
    SEProjectFactsInvalidGui,
    SEProjectFactsInvalidLanguages,
    SEProjectFactsInvalidModules,
    SEProjectFactsInvalidOpeningAnswers,
)
from hscaffold.model.module.setup.interview.topic.condition.condition import TopicCondition


class ProjectFacts(InterviewModel):
    """The facts of a project that decide which topics, questions and options are asked.

    Attributes:
        gui (bool): Whether the project declares a graphical interface.
        existing (bool): Whether it is an existing project.
        modules (List[str]): The modules that are on.
        languages (List[str]): The chosen language packs.
        opening_answers (List[str]): The topic IDs whose answer opens the topics that name them.
    """

    gui: bool = Field(default=False, description="Whether the project declares a graphical interface.")
    existing: bool = Field(default=False, description="Whether it is an existing project.")
    modules: List[str] = Field(default_factory=list, description="The modules that are on.")
    languages: List[str] = Field(default_factory=list, description="The chosen language packs.")
    opening_answers: List[str] = Field(
        default_factory=list, description="The topic IDs whose answer opens other topics."
    )

    @field_validator("gui", mode="before")
    def validate_gui(cls, value: JsonValue) -> bool:
        """Check the graphical interface flag.

        Args:
            value (JsonValue): The raw flag.

        Returns:
            bool: The flag, or False for None.

        Raises:
            SEProjectFactsInvalidGui: If it is not a bool.
        """
        if value is None:
            return False
        if isinstance(value, bool):
            return value
        raise SEProjectFactsInvalidGui(f"Invalid gui: {value!r}.", "Must be true or false.")

    @field_validator("existing", mode="before")
    def validate_existing(cls, value: JsonValue) -> bool:
        """Check the existing project flag.

        Args:
            value (JsonValue): The raw flag.

        Returns:
            bool: The flag, or False for None.

        Raises:
            SEProjectFactsInvalidExisting: If it is not a bool.
        """
        if value is None:
            return False
        if isinstance(value, bool):
            return value
        raise SEProjectFactsInvalidExisting(f"Invalid existing: {value!r}.", "Must be true or false.")

    @field_validator("modules", mode="before")
    def validate_modules(cls, value: JsonValue) -> List[str]:
        """Check the modules that are on.

        Args:
            value (JsonValue): The raw list.

        Returns:
            List[str]: The stripped modules, or an empty list for None.

        Raises:
            SEProjectFactsInvalidModules: If it is not a list of distinct known modules.
        """
        if value is None:
            return []
        if isinstance(value, list) and all(isinstance(item, str) for item in value):
            items = [str(item).strip() for item in value]
            if len(set(items)) == len(items) and all(item in TopicCondition.MODULES for item in items):
                return items
        raise SEProjectFactsInvalidModules(
            f"Invalid modules: {value!r}.",
            f"Must be a list of distinct names among {sorted(TopicCondition.MODULES)}.",
        )

    @field_validator("languages", mode="before")
    def validate_languages(cls, value: JsonValue) -> List[str]:
        """Check the chosen language packs.

        Args:
            value (JsonValue): The raw list.

        Returns:
            List[str]: The stripped pack IDs, or an empty list for None.

        Raises:
            SEProjectFactsInvalidLanguages: If it is not a list of distinct pack IDs.
        """
        if value is None:
            return []
        if isinstance(value, list) and all(isinstance(item, str) for item in value):
            items = [str(item).strip() for item in value]
            if len(set(items)) == len(items) and all(TopicCondition.PACK_ID.match(item) for item in items):
                return items
        raise SEProjectFactsInvalidLanguages(
            f"Invalid languages: {value!r}.",
            "Must be a list of distinct pack IDs in lower case, with digits and hyphens.",
        )

    @field_validator("opening_answers", mode="before")
    def validate_opening_answers(cls, value: JsonValue) -> List[str]:
        """Check the topics whose answer opens others.

        Args:
            value (JsonValue): The raw list.

        Returns:
            List[str]: The stripped topic IDs, or an empty list for None.

        Raises:
            SEProjectFactsInvalidOpeningAnswers: If it is not a list of distinct topic IDs.
        """
        if value is None:
            return []
        if isinstance(value, list) and all(isinstance(item, str) for item in value):
            items = [str(item).strip() for item in value]
            if len(set(items)) == len(items) and all(TopicCondition.TOPIC_ID.match(item) for item in items):
                return items
        raise SEProjectFactsInvalidOpeningAnswers(
            f"Invalid opening-answers: {value!r}.",
            "Must be a list of distinct topic IDs such as FT-01 or TT-12.",
        )
