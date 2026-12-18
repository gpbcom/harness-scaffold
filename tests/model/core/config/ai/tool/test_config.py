from __future__ import annotations

# Standard library imports
from typing import Dict

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.model.core.config.ai.tool.config import AiToolConfig
from hscaffold.model.core.config.ai.tool.enums import AiToolId, AiToolScope
from hscaffold.model.core.config.ai.tool.exception import SEAiToolConfigInvalidId, SEAiToolConfigInvalidScope
from hscaffold.model.core.config.harness.config.exception import SEHarnessConfigMissingKey, SEHarnessConfigUnknownKey


class TestAiToolConfig:
    def test_defaults(self) -> None:
        with pytest.raises(SEHarnessConfigMissingKey):
            AiToolConfig.model_validate({})
        assert AiToolConfig.SECTION == "ai-tools"

    def test_a_missing_scope_is_refused(self) -> None:
        with pytest.raises(SEHarnessConfigMissingKey) as error:
            AiToolConfig.model_validate({"id": "codex"})
        assert "ai-tools.scope" in error.value.cause

    def test_full_valid_construction(self) -> None:
        config = AiToolConfig.model_validate({"id": "  claude-code ", "scope": AiToolScope.GLOBAL})
        assert config.id is AiToolId.CLAUDE_CODE
        assert config.scope is AiToolScope.GLOBAL

    @pytest.mark.parametrize("tool_id", ["claude-code", "codex", "gemini", "cursor"])
    @pytest.mark.parametrize("scope", ["project", "global"])
    def test_every_listed_id_and_scope_is_accepted(self, tool_id: str, scope: str) -> None:
        config = AiToolConfig.model_validate({"id": tool_id, "scope": scope})
        assert (config.id.value, config.scope.value) == (tool_id, scope)

    @pytest.mark.parametrize("text", ["agents-md", "  agents-md ", " agents-md"])
    def test_agents_md_is_accepted_with_or_without_spaces(self, text: str) -> None:
        config = AiToolConfig.model_validate({"id": text, "scope": "project"})
        assert config.id is AiToolId.AGENTS_MD

    def test_vim_is_still_refused_with_its_exception(self) -> None:
        with pytest.raises(SEAiToolConfigInvalidId):
            AiToolConfig.model_validate({"id": "vim", "scope": "project"})

    def test_the_action_of_a_refused_id_names_agents_md(self) -> None:
        with pytest.raises(SEAiToolConfigInvalidId) as error:
            AiToolConfig.model_validate({"id": "vim", "scope": "project"})
        assert "For any other tool, use agents-md." in error.value.action

    @pytest.mark.parametrize(
        ("values", "exception"),
        [
            ({"id": None, "scope": "project"}, SEAiToolConfigInvalidId),
            ({"id": "codex", "scope": None}, SEAiToolConfigInvalidScope),
        ],
    )
    def test_none_becomes_the_default(self, values: Dict[str, JsonValue], exception: type) -> None:
        with pytest.raises(exception):
            AiToolConfig.model_validate(values)

    @pytest.mark.parametrize(
        ("values", "exception"),
        [
            ({"id": "vim", "scope": "project"}, SEAiToolConfigInvalidId),
            ({"id": "", "scope": "project"}, SEAiToolConfigInvalidId),
            ({"id": True, "scope": "project"}, SEAiToolConfigInvalidId),
            ({"id": 3, "scope": "project"}, SEAiToolConfigInvalidId),
            ({"id": "codex", "scope": "user"}, SEAiToolConfigInvalidScope),
            ({"id": "codex", "scope": ""}, SEAiToolConfigInvalidScope),
            ({"id": "codex", "scope": True}, SEAiToolConfigInvalidScope),
            ({"id": "codex", "scope": 3}, SEAiToolConfigInvalidScope),
        ],
    )
    def test_rejects_bad_values(self, values: Dict[str, JsonValue], exception: type) -> None:
        with pytest.raises(exception):
            AiToolConfig.model_validate(values)

    def test_a_refused_id_names_the_field_and_the_values(self) -> None:
        with pytest.raises(SEAiToolConfigInvalidId) as error:
            AiToolConfig.model_validate({"id": "vim", "scope": "project"})
        assert "ai-tools.id" in error.value.cause
        assert "Use one of: claude-code, codex, gemini, cursor." in error.value.action

    def test_a_refused_scope_names_the_field_and_the_values(self) -> None:
        with pytest.raises(SEAiToolConfigInvalidScope) as error:
            AiToolConfig.model_validate({"id": "codex", "scope": "user"})
        assert "ai-tools.scope" in error.value.cause
        assert "Use one of: project, global." in error.value.action

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(SEHarnessConfigUnknownKey) as error:
            AiToolConfig.model_validate({"id": "codex", "scope": "project", "colour": "red"})
        assert "ai-tools.colour" in error.value.cause
        assert "id, scope" in error.value.action

    def test_round_trip(self) -> None:
        config = AiToolConfig.model_validate({"id": "gemini", "scope": "global"})
        assert AiToolConfig.model_validate(config.model_dump()) == config
