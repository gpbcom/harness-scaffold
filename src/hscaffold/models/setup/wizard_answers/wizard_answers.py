from __future__ import annotations

# Standard library imports
from typing import ClassVar, List, Optional, Tuple

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_validator

# First-party imports
from hscaffold.models.config.ai_tools.ai_tool_config import AiToolConfig
from hscaffold.models.config.git.git_config import GitConfig
from hscaffold.models.config.modules.modules_config import ModulesConfig
from hscaffold.models.config.project.project_config import ProjectConfig
from hscaffold.models.config.project_management.project_management_config import ProjectManagementConfig
from hscaffold.models.setup.language_choices.language_choice import LanguageChoice
from hscaffold.models.setup.wizard_answers.exceptions import (
    SEWizardAnswersInvalidAiTools,
    SEWizardAnswersInvalidFromInterview,
    SEWizardAnswersInvalidLanguages,
)


class WizardAnswers(BaseModel):
    """The answers of the wizard, held in memory until the summary is confirmed.

    Attributes:
        model_config (ConfigDict): Forbids extra keys and freezes the model.
        INTERVIEW_KEYS (ClassVar[Tuple[str, ...]]): The sections of harness.yaml an interview answer can fill.
        project (Optional[ProjectConfig]): The project section.
        languages (List[LanguageChoice]): The languages chosen, with distinct ids.
        git (Optional[GitConfig]): The git section.
        project_management (Optional[ProjectManagementConfig]): The project-management section.
        ai_tools (List[AiToolConfig]): The AI tools chosen, with distinct ids.
        modules (Optional[ModulesConfig]): The modules section.
        from_interview (List[str]): The sections already answered by the requirements interview, not asked again.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    INTERVIEW_KEYS: ClassVar[Tuple[str, ...]] = (
        "project",
        "languages",
        "git",
        "project-management",
        "ai-tools",
        "modules",
    )

    project: Optional[ProjectConfig] = Field(default=None, description="The project section.")
    languages: List[LanguageChoice] = Field(default=[], description="The languages chosen, with distinct ids.")
    git: Optional[GitConfig] = Field(default=None, description="The git section.")
    project_management: Optional[ProjectManagementConfig] = Field(
        default=None, description="The project-management section."
    )
    ai_tools: List[AiToolConfig] = Field(default=[], description="The AI tools chosen, with distinct ids.")
    modules: Optional[ModulesConfig] = Field(default=None, description="The modules section.")
    from_interview: List[str] = Field(
        default=[], description="The sections already answered by the requirements interview."
    )

    @field_validator("languages", mode="before")
    def validate_languages(cls, value: JsonValue) -> List[LanguageChoice]:
        """Build the language choices, check that their ids are distinct, and turn ``None`` into ``[]``.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[LanguageChoice]: The choices.

        Raises:
            SEWizardAnswersInvalidLanguages: If the value is no list or repeats an id.
        """
        if value is None:
            return []
        if not isinstance(value, (list, tuple)):
            raise SEWizardAnswersInvalidLanguages(f"Invalid languages: {value!r}.", "Must be a list.")
        choices = [LanguageChoice.model_validate(item) for item in value]
        ids = [choice.id for choice in choices]
        if len(set(ids)) != len(ids):
            raise SEWizardAnswersInvalidLanguages(f"Invalid languages: {ids!r}.", "Must hold distinct ids.")
        return choices

    @field_validator("ai_tools", mode="before")
    def validate_ai_tools(cls, value: JsonValue) -> List[AiToolConfig]:
        """Build the AI tools, check that their ids are distinct, and turn ``None`` into ``[]``.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[AiToolConfig]: The AI tools.

        Raises:
            SEWizardAnswersInvalidAiTools: If the value is no list or repeats an id.
        """
        if value is None:
            return []
        if not isinstance(value, (list, tuple)):
            raise SEWizardAnswersInvalidAiTools(f"Invalid ai_tools: {value!r}.", "Must be a list.")
        tools = [AiToolConfig.model_validate(item) for item in value]
        ids = [tool.id for tool in tools]
        if len(set(ids)) != len(ids):
            raise SEWizardAnswersInvalidAiTools(f"Invalid ai_tools: {ids!r}.", "Must hold distinct ids.")
        return tools

    @field_validator("from_interview", mode="before")
    def validate_from_interview(cls, value: JsonValue) -> List[str]:
        """Check that the keys are distinct known interview keys, and turn ``None`` into ``[]``.

        Args:
            value (JsonValue): The raw input.

        Returns:
            List[str]: The keys.

        Raises:
            SEWizardAnswersInvalidFromInterview: If the value is no list of distinct known keys.
        """
        if value is None:
            return []
        if (
            not isinstance(value, (list, tuple))
            or any(key not in WizardAnswers.INTERVIEW_KEYS for key in value)
            or len(set(value)) != len(value)
        ):
            raise SEWizardAnswersInvalidFromInterview(
                f"Invalid from_interview: {value!r}.",
                f"Must be distinct keys among {', '.join(WizardAnswers.INTERVIEW_KEYS)}.",
            )
        return [str(key) for key in value]
