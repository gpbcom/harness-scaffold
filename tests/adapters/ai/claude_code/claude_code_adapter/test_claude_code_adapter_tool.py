from __future__ import annotations

# Standard library imports
import json
from pathlib import Path
from typing import Dict

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.adapters.ai.claude_code.claude_code_adapter import ClaudeCodeAdapter
from hscaffold.models.ai_adapters.enums import AdapterCapability
from hscaffold.models.ai_adapters.exceptions import SEAdapterOutputUnreadable
from hscaffold.models.config.ai_tools.enums import AiToolScope
from hscaffold.models.registry.enums import RegistryKind
from hscaffold.registry.registry import Registry

SECRET = "TOPSECRETCONTENT"


def a_stdout(**changes: JsonValue) -> str:
    payload: Dict[str, JsonValue] = {
        "type": "result",
        "is_error": False,
        "result": "Done.",
        "modelUsage": {"claude-opus": {"inputTokens": 10, "outputTokens": 5}},
    }
    payload.update(changes)
    return json.dumps(payload)


class TestClaudeCodeAdapterTool:
    def test_describe_gives_the_id_the_name_the_scopes_and_every_capability(self) -> None:
        description = ClaudeCodeAdapter().describe()

        assert description.id == "claude-code"
        assert description.name == "Claude Code"
        assert description.scopes == [AiToolScope.PROJECT, AiToolScope.GLOBAL]
        assert set(description.capabilities) == set(AdapterCapability)

    def test_nothing_is_lacking(self) -> None:
        adapter = ClaudeCodeAdapter()

        assert adapter.lacks() == []
        assert adapter.capability_gaps() == []

    def test_the_forbidden_actions_are_the_class_constant(self) -> None:
        assert ClaudeCodeAdapter().forbidden_actions() == list(ClaudeCodeAdapter.FORBIDDEN_ACTIONS)

    def test_the_forbidden_actions_are_distinct_and_kebab_case(self) -> None:
        actions = ClaudeCodeAdapter().forbidden_actions()

        assert len(actions) == len(set(actions))
        assert all("_" not in action and " " not in action for action in actions)

    @pytest.mark.parametrize("action", ["git-commit", "git-merge", "git-rebase", "git-stash", "git-reset", "git-push"])
    def test_the_git_actions_reserved_to_a_person_are_forbidden(self, action: str) -> None:
        assert action in ClaudeCodeAdapter().forbidden_actions()

    def test_an_empty_folder_has_no_instruction_files_and_stays_empty(self, tmp_path: Path) -> None:
        assert ClaudeCodeAdapter().instruction_files(tmp_path) == []
        assert list(tmp_path.iterdir()) == []

    def test_a_folder_with_the_instructions_and_the_claude_folder_lists_both(self, tmp_path: Path) -> None:
        (tmp_path / "CLAUDE.md").write_text("x", encoding="utf-8")
        (tmp_path / ".claude").mkdir()

        assert ClaudeCodeAdapter().instruction_files(tmp_path) == [tmp_path / "CLAUDE.md", tmp_path / ".claude"]

    def test_a_home_folder_with_only_the_claude_folder_lists_it(self, tmp_path: Path) -> None:
        (tmp_path / ".claude").mkdir()

        assert ClaudeCodeAdapter().instruction_files(tmp_path) == [tmp_path / ".claude"]

    def test_a_result_is_read_as_text_with_the_tokens_of_each_model(self) -> None:
        output = ClaudeCodeAdapter().read_output(a_stdout(), "", 0)

        assert output.text == "Done."
        assert output.result is None
        assert output.tokens == {"claude-opus": 15}

    def test_a_result_holding_a_json_object_is_the_structured_result(self) -> None:
        output = ClaudeCodeAdapter().read_output(a_stdout(result='{"a": 1}'), "", 0)

        assert output.result == {"a": 1}

    def test_a_structured_output_object_is_the_structured_result(self) -> None:
        output = ClaudeCodeAdapter().read_output(a_stdout(structured_output={"b": 2}), "", 0)

        assert output.result == {"b": 2}

    def test_without_model_usage_the_tokens_are_none(self) -> None:
        payload = json.loads(a_stdout())
        del payload["modelUsage"]

        assert ClaudeCodeAdapter().read_output(json.dumps(payload), "", 0).tokens is None

    @pytest.mark.parametrize(
        "stdout",
        [
            SECRET + " is not json",
            json.dumps([SECRET]),
            json.dumps({"type": "result", "note": SECRET}),
            json.dumps({"result": 5, "note": SECRET}),
            json.dumps({"is_error": True, "result": SECRET}),
        ],
        ids=["not-json", "list", "no-result", "non-string-result", "is-error"],
    )
    def test_an_unreadable_output_is_refused_without_quoting_it(self, stdout: str) -> None:
        with pytest.raises(SEAdapterOutputUnreadable) as caught:
            ClaudeCodeAdapter().read_output(stdout, "", 0)

        assert SECRET not in str(caught.value)

    def test_the_adapter_is_registered_as_claude_code(self) -> None:
        assert Registry().get(RegistryKind.AI_TOOL, "claude-code") is ClaudeCodeAdapter
