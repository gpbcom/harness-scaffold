from __future__ import annotations

# Standard library imports
from typing import ClassVar, List, Optional, Tuple

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, ValidationError, field_validator

# First-party imports
from hscaffold.model.core.config.ai.tool.config import AiToolConfig
from hscaffold.model.core.config.company.reference.exception import SEInvalidCompanyReferenceException
from hscaffold.model.core.config.company.reference.reference import CompanyReference
from hscaffold.model.core.config.git.config import GitConfig
from hscaffold.model.core.config.module.config import ModulesConfig
from hscaffold.model.core.config.pm.config import ProjectManagementConfig
from hscaffold.model.core.config.project.config import ProjectConfig
from hscaffold.model.module.setup.language.choice.choice import LanguageChoice
from hscaffold.model.module.setup.wizard.answer.exception import (
    SEWizardAnswersInvalidAiTools,
    SEWizardAnswersInvalidExtends,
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
        extends (Optional[str]): The company configuration chosen, as ``<git-url>@<version>``.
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
    extends: Optional[str] = Field(default=None, description="The company configuration, <git-url>@<version>.")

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

    @field_validator("extends", mode="before")
    def validate_extends(cls, value: JsonValue) -> Optional[str]:
        """Keep ``None`` and check that any other ``extends`` is a company reference at an exact version.

        Args:
            value (JsonValue): The raw input.

        Returns:
            Optional[str]: ``None``, or the text of the reference.

        Raises:
            SEWizardAnswersInvalidExtends: If the value is neither ``None`` nor ``<git-url>@<exact version>``.

        Notes:
            - **A value holding ``@`` is never quoted in the message**, since it may hold a password.
        """
        if value is None:
            return None
        try:
            return CompanyReference.model_validate(value).text
        except (SEInvalidCompanyReferenceException, ValidationError) as error:
            shown = "the value is not quoted" if CompanyReference.SEPARATOR in str(value) else repr(value)
            raise SEWizardAnswersInvalidExtends(
                f"Invalid extends: {shown}.", "Must be None or <git-url>@<exact version>."
            ) from error
