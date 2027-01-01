from __future__ import annotations

# Standard library imports
import json
from pathlib import Path

# Third-party imports
import pytest

# First-party imports
from hscaffold.extension.adapter.ai.codex.codex import CodexAdapter
from hscaffold.model.core.config.ai.tool.enums import AiToolScope
from hscaffold.model.extension.adapter.ai.enums import AdapterCapability
from hscaffold.model.extension.adapter.ai.exception import SEAdapterOutputUnreadable
from hscaffold.model.extension.adapter.ai.lack.lack import Lack
from hscaffold.model.extension.adapter.ai.run.enums import AgentTier
from hscaffold.model.extension.catalog.enums import ReasoningKind, ReasoningLevel


class TestCodexAdapterLacks:
    def test_what_codex_lacks_is_listed_in_order(self) -> None:
        lacks = CodexAdapter().lacks()

        assert [lack.capability.value for lack in lacks] == [
            "commands",
            "structured-output",
            "tool-limits",
            "rate-limit-answer",
            "turn-limit",
            "notify",
            "scheduled-run",
            "conversation",
        ]
        assert all(lack.replacement.strip() and lack.message.strip() for lack in lacks)

    def test_the_turn_limit_lack_names_the_time_limit_as_its_replacement(self) -> None:
        lack = next(lack for lack in CodexAdapter().lacks() if lack.capability == AdapterCapability.TURN_LIMIT)

        assert lack.replacement == "The engine's time limit, the timeout_s of the request, stands in for the turns."
        assert lack.message == "Codex has no turn limit, so the engine's time limit stands in for it."

    def test_the_missing_rate_limit_answer_is_listed_as_a_lack_and_nothing_is_marked(self) -> None:
        adapter = CodexAdapter()
        found = [lack for lack in adapter.lacks() if lack.capability == AdapterCapability.RATE_LIMIT_ANSWER]

        assert found == [
            Lack(
                capability=AdapterCapability.RATE_LIMIT_ANSWER,
                replacement="A rate-limited run ends as a failed run, and no hold is reported from the tool.",
                message=(
                    "Codex does not tell a rate-limit answer. "
                    "A rate-limited run ends as a failed run, and no hold is reported from the tool."
                ),
            )
        ]
        assert adapter.output_reader.tells_rate_limit() is False

    def test_reasoning_levels_are_a_capability(self) -> None:
        assert AdapterCapability.REASONING_LEVELS in CodexAdapter.CAPABILITIES
        assert AdapterCapability.TURN_LIMIT not in CodexAdapter.CAPABILITIES

    def test_the_models_come_from_the_openai_catalogue(self) -> None:
        adapter = CodexAdapter()

        assert CodexAdapter.CATALOG_PROVIDER == "openai"
        assert adapter.model_for_tier(AgentTier.STRONG) == "gpt-5-codex"
        assert adapter.model_for_tier(AgentTier.MID) == "gpt-5"
        assert adapter.model_for_tier(AgentTier.LIGHT) == "gpt-5-codex-mini"

    @pytest.mark.parametrize("level", list(ReasoningLevel))
    def test_each_reasoning_level_is_a_reasoning_effort_setting(self, level: ReasoningLevel) -> None:
        setting = CodexAdapter().setting_for_reasoning(level)

        assert setting is not None
        assert setting.kind == ReasoningKind.REASONING_EFFORT
        assert setting.value == level.value

    def test_the_commands_replacement_names_the_skills_folder(self) -> None:
        assert ".agents/skills" in CodexAdapter().lacks()[0].replacement

    def test_no_capability_gap_is_left_unreported(self) -> None:
        assert CodexAdapter().capability_gaps() == []

    def test_capabilities_and_lacks_cover_every_capability_without_overlap(self) -> None:
        lacking = {lack.capability for lack in CodexAdapter().lacks()}

        assert not (set(CodexAdapter.CAPABILITIES) & lacking)
        assert set(CodexAdapter.CAPABILITIES) | lacking == set(AdapterCapability)

    def test_describe_gives_the_id_the_name_the_scope_and_sorted_capabilities(self) -> None:
        description = CodexAdapter().describe()

        assert description.id == "codex"
        assert description.name == "Codex"
        assert description.scopes == [AiToolScope.PROJECT]
        assert [c.value for c in description.capabilities] == sorted(c.value for c in CodexAdapter.CAPABILITIES)

    def test_an_empty_folder_has_no_instruction_files_and_stays_empty(self, tmp_path: Path) -> None:
        assert CodexAdapter().instruction_files(tmp_path) == []
        assert list(tmp_path.iterdir()) == []

    def test_a_folder_with_the_instructions_and_the_codex_folder_lists_both(self, tmp_path: Path) -> None:
        (tmp_path / "AGENTS.md").write_text("x", encoding="utf-8")
        (tmp_path / ".codex").mkdir()

        assert CodexAdapter().instruction_files(tmp_path) == [tmp_path / "AGENTS.md", tmp_path / ".codex"]
        assert sorted(path.name for path in tmp_path.iterdir()) == [".codex", "AGENTS.md"]
        assert (tmp_path / "AGENTS.md").read_text(encoding="utf-8") == "x"

    def test_the_forbidden_actions_are_the_class_constant_without_repeat(self) -> None:
        actions = CodexAdapter().forbidden_actions()

        assert actions == list(CodexAdapter.FORBIDDEN_ACTIONS)
        assert len(actions) == len(set(actions))

    def test_the_interface_version_is_one(self) -> None:
        assert CodexAdapter.INTERFACE_VERSION == "1"

    def test_the_last_agent_message_and_the_tokens_are_read(self) -> None:
        stdout = "\n".join(
            [
                json.dumps({"type": "item.completed", "item": {"type": "agent_message", "text": "Done."}}),
                json.dumps({"type": "turn.completed", "usage": {"input_tokens": 10, "output_tokens": 5}}),
            ]
        )

        output = CodexAdapter().read_output(stdout, "", 0)

        assert output.text == "Done."
        assert output.model_dump()["tokens"] == {"codex": 15}

    def test_a_non_zero_exit_code_is_refused(self) -> None:
        with pytest.raises(SEAdapterOutputUnreadable):
            CodexAdapter().read_output("", "failed", 1)
