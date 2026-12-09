from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import List, Optional

# Third-party imports
import pytest

# First-party imports
from hscaffold.models.config.ai_tools.ai_tool_config import AiToolConfig
from hscaffold.models.config.ai_tools.enums import AiToolId, AiToolScope
from hscaffold.models.config.git.enums import GitHost
from hscaffold.models.config.git.git_config import GitConfig
from hscaffold.models.config.modules.modules_config import ModulesConfig
from hscaffold.models.config.project.project_config import ProjectConfig
from hscaffold.models.config.project_management.enums import ProjectManagementTool
from hscaffold.models.config.project_management.project_management_config import ProjectManagementConfig
from hscaffold.models.setup.language_choices.language_choice import LanguageChoice
from hscaffold.models.setup.wizard_answers.wizard_answers import WizardAnswers
from hscaffold.modules.setup.configurations.configuration import WizardConfiguration
from hscaffold.modules.setup.configurations.exceptions import SESetupConfigurationIncompleteError

PROJECT = ProjectConfig(name="acme-api")
GIT = GitConfig(host=GitHost.GITHUB)
MANAGEMENT = ProjectManagementConfig(tool=ProjectManagementTool.NONE)
TOOLS = [
    AiToolConfig(id=AiToolId.CODEX, scope=AiToolScope.PROJECT),
    AiToolConfig(id=AiToolId.CLAUDE_CODE, scope=AiToolScope.GLOBAL),
]


def answers(
    project: Optional[ProjectConfig] = PROJECT,
    git: Optional[GitConfig] = GIT,
    management: Optional[ProjectManagementConfig] = MANAGEMENT,
    languages: Optional[List[LanguageChoice]] = None,
    modules: Optional[ModulesConfig] = None,
) -> WizardAnswers:
    return WizardAnswers(
        project=project,
        languages=languages if languages is not None else [LanguageChoice(id="python")],
        git=git,
        project_management=management,
        ai_tools=TOOLS,
        modules=modules,
    )


class TestWizardConfiguration:
    def test_full_answers_give_a_config_equal_to_them(self) -> None:
        config = WizardConfiguration().build(answers())
        assert config.project == PROJECT
        assert config.git == GIT
        assert config.project_management == MANAGEMENT
        assert config.ai_tools == TOOLS

    def test_the_languages_keep_their_toolchains_and_their_order(self) -> None:
        choices = [LanguageChoice(id="python"), LanguageChoice(id="typescript", toolchain="npm")]
        config = WizardConfiguration().build(answers(languages=choices))
        assert [(language.id, language.toolchain) for language in config.languages] == [
            ("python", None),
            ("typescript", "npm"),
        ]

    def test_missing_modules_become_the_default_modules(self) -> None:
        assert WizardConfiguration().build(answers(modules=None)).modules == ModulesConfig()

    def test_given_modules_are_kept(self) -> None:
        modules = ModulesConfig()
        assert WizardConfiguration().build(answers(modules=modules)).modules == modules

    @pytest.mark.parametrize(
        ("missing", "key"),
        [("project", "project"), ("git", "git"), ("management", "project-management")],
    )
    def test_a_missing_section_is_refused_with_its_key(self, missing: str, key: str) -> None:
        with pytest.raises(SESetupConfigurationIncompleteError) as raised:
            WizardConfiguration().build(answers(**{missing: None}))
        assert key in raised.value.cause
        assert raised.value.action == "Answer every step of the wizard, then confirm the summary."

    def test_building_writes_nothing(self, tmp_path: Path) -> None:
        WizardConfiguration().build(answers())
        assert list(tmp_path.iterdir()) == []
