from __future__ import annotations

# Standard library imports
from typing import ClassVar, List, Set, Union

# Third-party imports
from pydantic import Field, JsonValue, field_validator, model_validator

# First-party imports
from hscaffold.models.config.ai_tools.ai_tool_config import AiToolConfig
from hscaffold.models.config.git.git_config import GitConfig
from hscaffold.models.config.harness_config.exceptions import (
    SEHarnessConfigInvalidAiTools,
    SEHarnessConfigInvalidLanguages,
)
from hscaffold.models.config.harness_section import HarnessSection
from hscaffold.models.config.modules.modules_config import ModulesConfig
from hscaffold.models.config.project.project_config import ProjectConfig
from hscaffold.models.config.project_management.project_management_config import ProjectManagementConfig


class HarnessConfig(HarnessSection):
    """The whole of harness.yaml.

    Attributes:
        SECTION (ClassVar[str]): The dotted path of the model, empty because it is the root.
        project (ProjectConfig): The project.
        languages (List[str]): The ids of the language packs, possibly none.
        git (GitConfig): The repository host and branches.
        project_management (ProjectManagementConfig): The project management tool.
        ai_tools (List[AiToolConfig]): The AI tools, possibly none, each id once.
        modules (ModulesConfig): The modules switched on or off.
    """

    SECTION: ClassVar[str] = ""

    project: ProjectConfig = Field(description="The project.")
    languages: List[str] = Field(description="The ids of the language packs, possibly none.")
    git: GitConfig = Field(description="The repository host and branches.")
    project_management: ProjectManagementConfig = Field(description="The project management tool.")
    ai_tools: List[AiToolConfig] = Field(description="The AI tools, possibly none, each id once.")
    modules: ModulesConfig = Field(default_factory=ModulesConfig, description="The modules switched on or off.")

    @field_validator("languages", mode="before")
    def validate_languages(cls, value: JsonValue) -> JsonValue:
        """Check that the languages are a list of distinct, non-empty strings.

        Args:
            value (JsonValue): The raw languages.

        Returns:
            JsonValue: The list of stripped language ids.

        Raises:
            SEHarnessConfigInvalidLanguages: If the value is not a list of distinct, non-empty strings.
        """
        action = "Give a list of language pack ids, such as [python, typescript]."
        if not isinstance(value, list):
            raise SEHarnessConfigInvalidLanguages(f"Invalid languages: {value!r}.", action)
        cleaned: List[str] = []
        for item in value:
            if not isinstance(item, str) or not item.strip():
                raise SEHarnessConfigInvalidLanguages(f"Invalid languages: {value!r}.", action)
            cleaned.append(item.strip())
        if len(set(cleaned)) != len(cleaned):
            raise SEHarnessConfigInvalidLanguages(
                f"Invalid languages: {value!r}.",
                "Give each language pack id once.",
            )
        return list(cleaned)

    @field_validator("ai_tools", mode="before")
    def validate_ai_tools(cls, value: JsonValue) -> JsonValue:
        """Check that the AI tools are a list.

        Args:
            value (JsonValue): The raw AI tools.

        Returns:
            JsonValue: The list, unchanged.

        Raises:
            SEHarnessConfigInvalidAiTools: If the value is not a list.
        """
        if isinstance(value, list):
            return value
        raise SEHarnessConfigInvalidAiTools(
            f"Invalid ai-tools: {value!r}.",
            "Give a list of {id, scope} mappings, such as [{id: claude-code, scope: project}].",
        )

    @field_validator("modules", mode="before")
    def validate_modules(cls, value: JsonValue) -> Union[JsonValue, ModulesConfig]:
        """Give ``None`` the default modules.

        Args:
            value (JsonValue): The raw modules.

        Returns:
            Union[JsonValue, ModulesConfig]: A default ``ModulesConfig`` for ``None``, else the value.
        """
        if value is None:
            return ModulesConfig()
        return value

    @model_validator(mode="after")
    def validate_ai_tool_ids(self) -> HarnessConfig:  # noqa: N804
        """Check that no AI tool is listed twice.

        Returns:
            HarnessConfig: The model.

        Raises:
            SEHarnessConfigInvalidAiTools: If an id is listed twice.
        """
        seen: Set[str] = set()
        for tool in self.ai_tools:
            if tool.id.value in seen:
                raise SEHarnessConfigInvalidAiTools(
                    f"Invalid ai-tools: the id {tool.id.value!r} is listed twice.",
                    "Give each AI tool id once.",
                )
            seen.add(tool.id.value)
        return self
