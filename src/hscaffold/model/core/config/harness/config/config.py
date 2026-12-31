from __future__ import annotations

# Standard library imports
from typing import ClassVar, List, Optional, Sequence, Set, Union
from urllib.parse import urlsplit

# Third-party imports
from pydantic import Field, JsonValue, field_validator, model_validator

# First-party imports
from hscaffold.model.core.config.ai.tool.config import AiToolConfig
from hscaffold.model.core.config.board.config import BoardConfig
from hscaffold.model.core.config.company.reference.exception import SEInvalidCompanyReferenceException
from hscaffold.model.core.config.company.reference.reference import CompanyReference
from hscaffold.model.core.config.git.config import GitConfig
from hscaffold.model.core.config.harness.config.exception import (
    SEHarnessConfigInvalidAiTools,
    SEHarnessConfigInvalidExtends,
    SEHarnessConfigInvalidLanguages,
    SEHarnessConfigInvalidTelemetry,
)
from hscaffold.model.core.config.harness.pack.config import PacksConfig
from hscaffold.model.core.config.harness_section import HarnessSection
from hscaffold.model.core.config.interface.gui.config import GuiConfig
from hscaffold.model.core.config.language.config import LanguageConfig
from hscaffold.model.core.config.language.toolchain.toolchain import PackToolchains
from hscaffold.model.core.config.module.config import ModulesConfig
from hscaffold.model.core.config.module.qa.config import QaConfig
from hscaffold.model.core.config.orchestrator.config import OrchestratorConfig
from hscaffold.model.core.config.pm.config import ProjectManagementConfig
from hscaffold.model.core.config.project.config import ProjectConfig
from hscaffold.model.core.config.release.config import ReleaseConfig
from hscaffold.model.core.config.rule.config import RulesConfig
from hscaffold.model.core.config.spec.config import SpecsConfig
from hscaffold.model.core.config.team.config import TeamConfig
from hscaffold.model.core.config.ticket.config import TicketsConfig


class HarnessConfig(HarnessSection):
    """The whole of harness.yaml.

    Attributes:
        SECTION (ClassVar[str]): The dotted path of the model, empty because it is the root.
        project (ProjectConfig): The project.
        languages (List[LanguageConfig]): The language packs, possibly none, each id once.
        git (GitConfig): The repository host and branches.
        project_management (ProjectManagementConfig): The project management tool.
        ai_tools (List[AiToolConfig]): The AI tools, possibly none, each id once.
        modules (ModulesConfig): The modules switched on or off.
        rules (Optional[RulesConfig]): The rules section, absent unless the file writes it.
        specs (Optional[SpecsConfig]): The specs section, absent unless the file writes it.
        telemetry (Optional[bool]): Whether telemetry is on, absent unless the file writes it.
        orchestrator (Optional[OrchestratorConfig]): The orchestrator section, absent unless the file writes it.
        gui (Optional[GuiConfig]): The gui section, absent unless the file writes it.
        team (Optional[TeamConfig]): The team section, absent for a project of one person.
        board (Optional[BoardConfig]): The board section, absent unless the file writes it.
        release (Optional[ReleaseConfig]): The release section, absent unless the file writes it.
        qa (Optional[QaConfig]): The qa section, absent unless the file writes it.
        tickets (Optional[TicketsConfig]): The tickets section, absent unless the file writes it.
        packs (Optional[PacksConfig]): The packs section, absent unless the file writes it.
        extends (Optional[str]): The company configuration the project extends, absent unless the file writes it,
            and left out of every dump then.
    """

    SECTION: ClassVar[str] = ""

    project: ProjectConfig = Field(description="The project.")
    languages: List[LanguageConfig] = Field(description="The language packs, possibly none, each id once.")
    git: GitConfig = Field(description="The repository host and branches.")
    project_management: ProjectManagementConfig = Field(description="The project management tool.")
    ai_tools: List[AiToolConfig] = Field(description="The AI tools, possibly none, each id once.")
    modules: ModulesConfig = Field(default_factory=ModulesConfig, description="The modules switched on or off.")
    rules: Optional[RulesConfig] = Field(default=None, description="The rules section, absent unless written.")
    specs: Optional[SpecsConfig] = Field(default=None, description="The specs section, absent unless written.")
    telemetry: Optional[bool] = Field(default=None, description="Whether telemetry is on, absent unless written.")
    orchestrator: Optional[OrchestratorConfig] = Field(
        default=None, description="The orchestrator section, absent unless written."
    )
    gui: Optional[GuiConfig] = Field(default=None, description="The gui section, absent unless written.")
    team: Optional[TeamConfig] = Field(default=None, description="The team section, absent unless written.")
    board: Optional[BoardConfig] = Field(default=None, description="The board section, absent unless written.")
    release: Optional[ReleaseConfig] = Field(default=None, description="The release section, absent unless written.")
    qa: Optional[QaConfig] = Field(default=None, description="The qa section, absent unless written.")
    tickets: Optional[TicketsConfig] = Field(default=None, description="The tickets section, absent unless written.")
    packs: Optional[PacksConfig] = Field(default=None, description="The packs section, absent unless written.")
    extends: Optional[str] = Field(
        default=None,
        exclude_if=lambda value: value is None,
        description="The company configuration the project extends, a Git URL at an exact version.",
    )

    @field_validator("languages", mode="before")
    def validate_languages(cls, value: JsonValue) -> JsonValue:
        """Check that the languages are a list of bare ids or mappings.

        Args:
            value (JsonValue): The raw languages.

        Returns:
            JsonValue: The list, each bare id turned into an ``{id}`` mapping.

        Raises:
            SEHarnessConfigInvalidLanguages: If the value is not a list, or an item is neither a non-empty string
                nor a mapping.
        """
        action = "Give a list of the ids of the installed language packs."
        if not isinstance(value, list):
            raise SEHarnessConfigInvalidLanguages(f"Invalid languages: {value!r}.", action)
        entries: List[JsonValue] = []
        for item in value:
            if isinstance(item, str) and item.strip():
                entries.append({"id": item.strip()})
            elif isinstance(item, (dict, LanguageConfig)):
                entries.append(item)
            else:
                raise SEHarnessConfigInvalidLanguages(f"Invalid languages: {value!r}.", action)
        return entries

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

    @field_validator("rules", mode="before")
    def validate_rules(cls, value: JsonValue) -> Union[JsonValue, RulesConfig]:
        """Leave the rules section to ``RulesConfig``, which raises its own exceptions.

        Args:
            value (JsonValue): The raw rules section.

        Returns:
            Union[JsonValue, RulesConfig]: ``None`` for ``None``, else the value.
        """
        if value is None:
            return None
        return value

    @field_validator("team", mode="before")
    def validate_team(cls, value: JsonValue) -> Union[JsonValue, TeamConfig]:
        """Leave the team section to ``TeamConfig``, which raises its own exceptions.

        Args:
            value (JsonValue): The raw team section.

        Returns:
            Union[JsonValue, TeamConfig]: ``None`` for ``None``, else the value.
        """
        if value is None:
            return None
        return value

    @field_validator("board", mode="before")
    def validate_board(cls, value: JsonValue) -> Union[JsonValue, BoardConfig]:
        """Leave the board section to ``BoardConfig``, which raises its own exceptions.

        Args:
            value (JsonValue): The raw board section.

        Returns:
            Union[JsonValue, BoardConfig]: ``None`` for ``None``, else the value.
        """
        if value is None:
            return None
        return value

    @field_validator("release", mode="before")
    def validate_release(cls, value: JsonValue) -> Union[JsonValue, ReleaseConfig]:
        """Leave the release section to ``ReleaseConfig``, which raises its own exceptions.

        Args:
            value (JsonValue): The raw release section.

        Returns:
            Union[JsonValue, ReleaseConfig]: ``None`` for ``None``, else the value.
        """
        if value is None:
            return None
        return value

    @field_validator("qa", mode="before")
    def validate_qa(cls, value: JsonValue) -> Union[JsonValue, QaConfig]:
        """Leave the qa section to ``QaConfig``, which raises its own exceptions.

        Args:
            value (JsonValue): The raw qa section.

        Returns:
            Union[JsonValue, QaConfig]: ``None`` for ``None``, else the value.
        """
        if value is None:
            return None
        return value

    @field_validator("tickets", mode="before")
    def validate_tickets(cls, value: JsonValue) -> Union[JsonValue, TicketsConfig]:
        """Leave the tickets section to ``TicketsConfig``, which raises its own exceptions.

        Args:
            value (JsonValue): The raw tickets section.

        Returns:
            Union[JsonValue, TicketsConfig]: ``None`` for ``None``, else the value.
        """
        if value is None:
            return None
        return value

    @field_validator("packs", mode="before")
    def validate_packs(cls, value: JsonValue) -> Union[JsonValue, PacksConfig]:
        """Leave the packs section to ``PacksConfig``, which raises its own exceptions.

        Args:
            value (JsonValue): The raw packs section.

        Returns:
            Union[JsonValue, PacksConfig]: ``None`` for ``None``, else the value.
        """
        if value is None:
            return None
        return value

    @field_validator("gui", mode="before")
    def validate_gui(cls, value: JsonValue) -> Union[JsonValue, GuiConfig]:
        """Leave the gui section to ``GuiConfig``, which raises its own exceptions.

        Args:
            value (JsonValue): The raw gui section.

        Returns:
            Union[JsonValue, GuiConfig]: ``None`` for ``None``, else the value.
        """
        if value is None:
            return None
        return value

    @field_validator("specs", mode="before")
    def validate_specs(cls, value: JsonValue) -> Union[JsonValue, SpecsConfig]:
        """Leave the specs section to ``SpecsConfig``, which raises its own exceptions.

        Args:
            value (JsonValue): The raw specs section.

        Returns:
            Union[JsonValue, SpecsConfig]: ``None`` for ``None``, else the value.
        """
        if value is None:
            return None
        return value

    @field_validator("telemetry", mode="before")
    def validate_telemetry(cls, value: JsonValue) -> Optional[bool]:
        """Check that the telemetry key is true or false.

        Args:
            value (JsonValue): The raw telemetry key.

        Returns:
            Optional[bool]: ``None`` for ``None``, else the boolean.

        Raises:
            SEHarnessConfigInvalidTelemetry: If the value is neither ``None`` nor a boolean.
        """
        if value is None:
            return None
        if isinstance(value, bool):
            return value
        raise SEHarnessConfigInvalidTelemetry(f"Invalid telemetry: {value!r}.", "Must be true or false.")

    @field_validator("orchestrator", mode="before")
    def validate_orchestrator(cls, value: JsonValue) -> Union[JsonValue, OrchestratorConfig]:
        """Leave the orchestrator section to ``OrchestratorConfig``, which raises its own exceptions.

        Args:
            value (JsonValue): The raw orchestrator section.

        Returns:
            Union[JsonValue, OrchestratorConfig]: ``None`` for ``None``, else the value.
        """
        if value is None:
            return None
        return value

    @field_validator("extends", mode="before")
    def validate_extends(cls, value: JsonValue) -> Optional[str]:
        """Check that ``extends`` is a company reference at an exact version.

        Args:
            value (JsonValue): The raw key.

        Returns:
            Optional[str]: ``None`` for ``None``, else the text of the reference.

        Raises:
            SEHarnessConfigInvalidExtends: If the value is no ``<git-url>@<exact version>``.

        Notes:
            - **A value holding a credential is never quoted in the message.**
        """
        if value is None:
            return None
        try:
            return CompanyReference.model_validate(value).text
        except SEInvalidCompanyReferenceException as error:
            location = value.get("url") if isinstance(value, dict) else value
            try:
                parts = urlsplit(str(location))
                secret = parts.password is not None or (
                    parts.username is not None and parts.scheme in CompanyReference.CREDENTIAL_SCHEMES
                )
            except ValueError:
                secret = True
            shown = "the value is not quoted" if secret else repr(value)
            raise SEHarnessConfigInvalidExtends(
                f"Invalid extends: {shown}.", "Must be <git-url>@<exact version>, never a range or latest."
            ) from error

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

    @model_validator(mode="after")
    def validate_language_ids(self) -> HarnessConfig:  # noqa: N804
        """Check that no language pack is listed twice.

        Returns:
            HarnessConfig: The model.

        Raises:
            SEHarnessConfigInvalidLanguages: If an id is listed twice.
        """
        seen: Set[str] = set()
        for language in self.languages:
            if language.id in seen:
                raise SEHarnessConfigInvalidLanguages(
                    f"Invalid languages: the id {language.id!r} is listed twice.",
                    "Give each language pack id once.",
                )
            seen.add(language.id)
        return self

    ############################
    # Publicly Exposed Methods #
    ############################

    @property
    def language_ids(self) -> List[str]:
        """List the ids of the language packs.

        Returns:
            List[str]: The ids, in order.
        """
        return [language.id for language in self.languages]

    @property
    def company(self) -> Optional[CompanyReference]:
        """Give the company configuration the project extends.

        Returns:
            Optional[CompanyReference]: The reference, or ``None`` when there is no ``extends``.
        """
        return None if self.extends is None else CompanyReference.model_validate(self.extends)

    def check_toolchains(self, toolchains: Sequence[PackToolchains]) -> None:
        """Check the toolchain of each language against the toolchains its pack declares.

        Args:
            toolchains (Sequence[PackToolchains]): The declared toolchains of each pack.

        Raises:
            SELanguageConfigUnknownToolchain: If a toolchain is not declared by its pack.
        """
        declared = {entry.pack_id: entry.toolchains for entry in toolchains}
        for language in self.languages:
            if language.id in declared:
                language.check_toolchain(declared[language.id])

    def without_default_toolchains(self, toolchains: Sequence[PackToolchains]) -> HarnessConfig:
        """Drop each language's toolchain when it is its pack's default.

        Args:
            toolchains (Sequence[PackToolchains]): The declared toolchains of each pack.

        Returns:
            HarnessConfig: A copy whose languages went through ``without_default_toolchain``.
        """
        declared = {entry.pack_id: entry.toolchains for entry in toolchains}
        languages = [
            language.without_default_toolchain(declared[language.id]) if language.id in declared else language
            for language in self.languages
        ]
        return self.model_copy(update={"languages": languages})
