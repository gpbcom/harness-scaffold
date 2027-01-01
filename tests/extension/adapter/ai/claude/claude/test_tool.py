from __future__ import annotations

# Standard library imports
import json
from pathlib import Path
from typing import Dict

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.extension.adapter.ai.claude.claude import ClaudeCodeAdapter
from hscaffold.extension.registry.registry import Registry
from hscaffold.model.core.config.ai.tool.enums import AiToolScope
from hscaffold.model.extension.adapter.ai.enums import AdapterCapability
from hscaffold.model.extension.adapter.ai.exception import SEAdapterOutputUnreadable
from hscaffold.model.extension.adapter.ai.lack.lack import Lack
from hscaffold.model.extension.adapter.ai.run.enums import AgentTier
from hscaffold.model.extension.adapter.ai.run.request.request import AgentRequest
from hscaffold.model.extension.catalog.enums import ReasoningKind, ReasoningLevel
from hscaffold.model.extension.registry.enums import RegistryKind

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
    def test_describe_gives_the_id_the_name_the_scopes_and_the_capabilities(self) -> None:
        description = ClaudeCodeAdapter().describe()

        assert description.id == "claude-code"
        assert description.name == "Claude Code"
        assert description.scopes == [AiToolScope.PROJECT, AiToolScope.GLOBAL]
        capabilities = {capability.value for capability in description.capabilities}
        every = {capability.value for capability in AdapterCapability}
        assert capabilities == every - {"rate-limit-answer", "scheduled-run", "conversation"}
        assert {"plugin-bundle", "mcp-client", "notify"} <= capabilities

    def test_only_the_rate_limit_answer_the_scheduled_run_and_the_conversation_are_lacking(self) -> None:
        adapter = ClaudeCodeAdapter()

        lacks = adapter.lacks()
        assert [lack.capability.value for lack in lacks] == ["rate-limit-answer", "scheduled-run", "conversation"]
        assert lacks[0] == Lack(
            capability=AdapterCapability.RATE_LIMIT_ANSWER,
            replacement="A rate-limited run ends as a failed run, and no hold is reported from the tool.",
            message=(
                "Claude Code does not tell a rate-limit answer. "
                "A rate-limited run ends as a failed run, and no hold is reported from the tool."
            ),
        )
        assert adapter.capability_gaps() == []

    def test_the_models_come_from_the_anthropic_catalogue(self) -> None:
        assert ClaudeCodeAdapter.CATALOG_PROVIDER == "anthropic"
        assert "TIER_MODELS" not in vars(ClaudeCodeAdapter)

    @pytest.mark.parametrize(
        ("tier", "model"),
        [(AgentTier.STRONG, "opus"), (AgentTier.MID, "sonnet"), (AgentTier.LIGHT, "haiku")],
    )
    def test_the_catalogue_gives_each_tier_its_model(self, tier: AgentTier, model: str) -> None:
        assert ClaudeCodeAdapter().model_for_tier(tier) == model

    @pytest.mark.parametrize("level", list(ReasoningLevel))
    def test_each_reasoning_level_is_an_effort_setting(self, level: ReasoningLevel) -> None:
        setting = ClaudeCodeAdapter().setting_for_reasoning(level)

        assert setting is not None
        assert setting.kind == ReasoningKind.EFFORT
        assert setting.level == level
        assert setting.value == level.value

    def test_a_request_with_reasoning_and_turns_lacks_nothing(self, tmp_path: Path) -> None:
        request = AgentRequest(
            task_id="K06",
            tier=AgentTier.MID,
            prompt="Go.",
            tools=[],
            worktree=str(tmp_path),
            timeout_s=60,
            reasoning=ReasoningLevel.HIGH,
            max_turns=5,
        )

        assert ClaudeCodeAdapter().lacks_for(request) == []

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
        assert output.model_dump()["tokens"] == {"claude-opus": 15}

    def test_a_result_holding_a_json_object_is_the_structured_result(self) -> None:
        output = ClaudeCodeAdapter().read_output(a_stdout(result='{"a": 1}'), "", 0)

        assert output.model_dump()["result"] == {"a": 1}

    def test_a_structured_output_object_is_the_structured_result(self) -> None:
        output = ClaudeCodeAdapter().read_output(a_stdout(structured_output={"b": 2}), "", 0)

        assert output.model_dump()["result"] == {"b": 2}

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
