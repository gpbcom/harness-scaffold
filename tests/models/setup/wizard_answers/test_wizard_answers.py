from __future__ import annotations

# Standard library imports
from typing import Dict, List, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.exceptions import SEInvalidModelException
from hscaffold.models.config.ai_tools.ai_tool_config import AiToolConfig
from hscaffold.models.config.modules.modules_config import ModulesConfig
from hscaffold.models.config.project.project_config import ProjectConfig
from hscaffold.models.setup.language_choices.language_choice import LanguageChoice
from hscaffold.models.setup.wizard_answers.exceptions import (
    SEInvalidWizardAnswersException,
    SEWizardAnswersInvalidAiTools,
    SEWizardAnswersInvalidFromInterview,
    SEWizardAnswersInvalidLanguages,
)
from hscaffold.models.setup.wizard_answers.wizard_answers import WizardAnswers


class TestWizardAnswers:
    def test_defaults(self) -> None:
        answers = WizardAnswers()
        assert answers.project is None
        assert answers.languages == []
        assert answers.git is None
        assert answers.project_management is None
        assert answers.ai_tools == []
        assert answers.modules is None
        assert answers.from_interview == []

    def test_full_valid_construction(self) -> None:
        answers = WizardAnswers(
            project=ProjectConfig(name="demo"),
            languages=[LanguageChoice(id="python"), LanguageChoice(id="typescript", toolchain="npm")],
            ai_tools=[AiToolConfig.model_validate({"id": "claude-code", "scope": "project"})],
            modules=ModulesConfig(),
            from_interview=["project", "ai-tools"],
        )
        assert answers.project is not None
        assert answers.project.name == "demo"
        assert [choice.id for choice in answers.languages] == ["python", "typescript"]
        assert [tool.id.value for tool in answers.ai_tools] == ["claude-code"]
        assert answers.from_interview == ["project", "ai-tools"]

    def test_none_becomes_the_default(self) -> None:
        answers = WizardAnswers.model_validate({"languages": None, "ai_tools": None, "from_interview": None})
        assert answers.languages == []
        assert answers.ai_tools == []
        assert answers.from_interview == []

    def test_the_interview_keys_are_the_harness_sections(self) -> None:
        assert WizardAnswers.INTERVIEW_KEYS == (
            "project",
            "languages",
            "git",
            "project-management",
            "ai-tools",
            "modules",
        )

    @pytest.mark.parametrize("key", ["project", "languages", "git", "project-management", "ai-tools", "modules"])
    def test_a_good_interview_key_is_accepted(self, key: str) -> None:
        assert WizardAnswers(from_interview=[key]).from_interview == [key]

    @pytest.mark.parametrize(
        ("field", "value", "error"),
        [
            ("languages", [{"id": "python"}, "python"], SEWizardAnswersInvalidLanguages),
            (
                "ai_tools",
                [{"id": "codex", "scope": "project"}, {"id": "codex", "scope": "global"}],
                SEWizardAnswersInvalidAiTools,
            ),
            ("from_interview", ["git", "git"], SEWizardAnswersInvalidFromInterview),
            ("from_interview", ["ai_tools"], SEWizardAnswersInvalidFromInterview),
            ("from_interview", ["unknown"], SEWizardAnswersInvalidFromInterview),
            ("from_interview", [5], SEWizardAnswersInvalidFromInterview),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, error: Type[SEInvalidModelException]) -> None:
        data: Dict[str, JsonValue] = {field: value}
        with pytest.raises(error):
            WizardAnswers.model_validate(data)

    def test_duplicate_language_ids_are_refused(self) -> None:
        with pytest.raises(SEWizardAnswersInvalidLanguages):
            WizardAnswers(languages=[LanguageChoice(id="python"), LanguageChoice(id="python", toolchain="uv")])

    def test_duplicate_ai_tool_ids_are_refused(self) -> None:
        tools: List[AiToolConfig] = [
            AiToolConfig.model_validate({"id": "gemini", "scope": "project"}),
            AiToolConfig.model_validate({"id": "gemini", "scope": "global"}),
        ]
        with pytest.raises(SEWizardAnswersInvalidAiTools):
            WizardAnswers(ai_tools=tools)

    def test_an_interview_key_outside_the_known_keys_is_refused(self) -> None:
        with pytest.raises(SEWizardAnswersInvalidFromInterview):
            WizardAnswers(from_interview=["tickets"])

    def test_a_bad_value_is_an_invalid_wizard_answers_exception(self) -> None:
        with pytest.raises(SEInvalidWizardAnswersException):
            WizardAnswers(from_interview=["tickets"])

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            WizardAnswers.model_validate({"extra": 1})

    def test_round_trip(self) -> None:
        answers = WizardAnswers(
            project=ProjectConfig(name="demo", description="Text."),
            languages=[LanguageChoice(id="python"), LanguageChoice(id="typescript", toolchain="npm")],
            ai_tools=[AiToolConfig.model_validate({"id": "codex", "scope": "global"})],
            modules=ModulesConfig(),
            from_interview=["languages"],
        )
        assert WizardAnswers.model_validate(answers.model_dump()) == answers
        assert WizardAnswers.model_validate_json(answers.model_dump_json()) == answers
