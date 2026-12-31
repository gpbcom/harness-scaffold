from __future__ import annotations

# Standard library imports
from typing import Dict, List, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.core.config.ai.tool.config import AiToolConfig
from hscaffold.model.core.config.module.config import ModulesConfig
from hscaffold.model.core.config.project.config import ProjectConfig
from hscaffold.model.module.setup.language.choice.choice import LanguageChoice
from hscaffold.model.module.setup.wizard.answer.answers import WizardAnswers
from hscaffold.model.module.setup.wizard.answer.exception import (
    SEInvalidWizardAnswersException,
    SEWizardAnswersInvalidAiTools,
    SEWizardAnswersInvalidExtends,
    SEWizardAnswersInvalidFromInterview,
    SEWizardAnswersInvalidLanguages,
)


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
        assert answers.extends is None

    def test_full_valid_construction(self) -> None:
        answers = WizardAnswers(
            project=ProjectConfig(name="demo"),
            languages=[LanguageChoice(id="python"), LanguageChoice(id="typescript", toolchain="npm")],
            ai_tools=[AiToolConfig.model_validate({"id": "claude-code", "scope": "project"})],
            modules=ModulesConfig(),
            from_interview=["project", "ai-tools"],
            extends="https://github.com/acme/company.git@v1.2.0",
        )
        assert answers.extends == "https://github.com/acme/company.git@v1.2.0"
        assert answers.project is not None
        assert answers.project.name == "demo"
        assert [choice.id for choice in answers.languages] == ["python", "typescript"]
        assert [tool.id.value for tool in answers.ai_tools] == ["claude-code"]
        assert answers.from_interview == ["project", "ai-tools"]

    def test_none_becomes_the_default(self) -> None:
        answers = WizardAnswers.model_validate(
            {"languages": None, "ai_tools": None, "from_interview": None, "extends": None}
        )
        assert answers.languages == []
        assert answers.ai_tools == []
        assert answers.from_interview == []
        assert answers.extends is None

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
            extends="git@host:acme/company.git@v1.2.0",
        )
        assert WizardAnswers.model_validate(answers.model_dump()) == answers
        assert WizardAnswers.model_validate_json(answers.model_dump_json()) == answers

    @pytest.mark.parametrize(
        "value",
        ["https://github.com/acme/company.git@v1.2.0", "git@host:acme/company.git@v1.2.0"],
    )
    def test_an_exact_extends_is_kept(self, value: str) -> None:
        assert WizardAnswers(extends=value).extends == value

    @pytest.mark.parametrize(
        "value",
        [
            "https://github.com/acme/company.git@latest",
            "https://github.com/acme/company.git@^1.2.0",
            "https://github.com/acme/company.git@>=1.0.0",
            "https://github.com/acme/company.git@1.x",
            "https://github.com/acme/company.git",
            "",
            7,
        ],
    )
    def test_an_extends_that_is_no_exact_version_is_refused(self, value: JsonValue) -> None:
        with pytest.raises(SEWizardAnswersInvalidExtends):
            WizardAnswers.model_validate({"extends": value})
