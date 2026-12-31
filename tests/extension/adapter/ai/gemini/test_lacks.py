from __future__ import annotations

# Standard library imports
from pathlib import Path

# Third-party imports
import pytest

# First-party imports
from hscaffold.extension.adapter.ai.gemini.gemini import GeminiAdapter
from hscaffold.extension.adapter.ai.tool import AiToolAdapter
from hscaffold.model.extension.adapter.ai.enums import AdapterCapability
from hscaffold.model.extension.adapter.ai.lack.lack import Lack
from hscaffold.model.extension.adapter.ai.run.enums import AgentTier
from hscaffold.model.extension.catalog.enums import ReasoningKind, ReasoningLevel


class TestGeminiAdapterLacks:
    def test_gemini_lacks_structured_output_the_rate_limit_answer_reasoning_and_turns_in_order(self) -> None:
        lacks = GeminiAdapter().lacks()

        found = [lack.capability for lack in lacks]
        assert found.count(AdapterCapability.SKILL_INVOCATION) == 1
        assert [capability for capability in found if capability != AdapterCapability.SKILL_INVOCATION] == [
            AdapterCapability.STRUCTURED_OUTPUT,
            AdapterCapability.RATE_LIMIT_ANSWER,
            AdapterCapability.REASONING_LEVELS,
            AdapterCapability.TURN_LIMIT,
            *[capability for capability, _, _ in AiToolAdapter.DESKTOP_LACKS],
        ]
        assert all(lack.replacement.strip() and lack.message.strip() for lack in lacks)

    def test_the_derived_lacks_have_the_texts_of_the_interface(self) -> None:
        lacks = GeminiAdapter().lacks()
        _, _, reasoning, turns = [lack for lack in lacks if lack.capability != AdapterCapability.SKILL_INVOCATION][:4]

        assert reasoning.replacement == "The tier's model alone, with the provider's default reasoning."
        assert reasoning.message == "Gemini CLI has no setting for a reasoning level, so the level is ignored."
        assert turns.replacement == "The engine's time limit, the timeout_s of the request, stands in for the turns."
        assert turns.message == "Gemini CLI has no turn limit, so the engine's time limit stands in for it."

    def test_the_missing_rate_limit_answer_is_listed_as_a_lack_and_nothing_is_marked(self) -> None:
        adapter = GeminiAdapter()
        found = [lack for lack in adapter.lacks() if lack.capability == AdapterCapability.RATE_LIMIT_ANSWER]

        assert found == [
            Lack(
                capability=AdapterCapability.RATE_LIMIT_ANSWER,
                replacement="A rate-limited run ends as a failed run, and no hold is reported from the tool.",
                message=(
                    "Gemini CLI does not tell a rate-limit answer. "
                    "A rate-limited run ends as a failed run, and no hold is reported from the tool."
                ),
            )
        ]
        assert adapter.output_reader.tells_rate_limit() is False

    def test_the_five_default_desktop_lacks_end_the_list_and_the_profile_has_none(self) -> None:
        adapter = GeminiAdapter()

        assert adapter.lacks()[-5:] == [
            Lack(capability=capability, replacement=replacement, message=message.format(name=adapter.DISPLAY_NAME))
            for capability, replacement, message in AiToolAdapter.DESKTOP_LACKS
        ]
        assert [lack.capability.value for lack in adapter.lacks()[-5:]] == [
            "plugin-bundle",
            "mcp-client",
            "notify",
            "scheduled-run",
            "conversation",
        ]
        assert all("not documented" in lack.message for lack in adapter.lacks()[-5:])
        assert adapter.desktop_profile().has() == []

    def test_the_catalogue_provider_is_google(self) -> None:
        assert GeminiAdapter.CATALOG_PROVIDER == "google"

    @pytest.mark.parametrize(
        ("tier", "model"),
        [
            (AgentTier.STRONG, "gemini-2.5-pro"),
            (AgentTier.MID, "gemini-2.5-flash"),
            (AgentTier.LIGHT, "gemini-2.5-flash-lite"),
        ],
    )
    def test_each_tier_gives_its_model_from_the_catalogue(self, tier: AgentTier, model: str) -> None:
        assert GeminiAdapter().model_for_tier(tier) == model

    @pytest.mark.parametrize(
        ("level", "value"),
        [(ReasoningLevel.LOW, "1024"), (ReasoningLevel.MEDIUM, "8192"), (ReasoningLevel.HIGH, "24576")],
    )
    def test_the_provider_has_a_thinking_budget_for_each_level(self, level: ReasoningLevel, value: str) -> None:
        setting = GeminiAdapter().setting_for_reasoning(level)

        assert setting is not None
        assert setting.kind == ReasoningKind.THINKING_BUDGET
        assert setting.level == level
        assert setting.value == value

    def test_no_capability_gap_is_left_unreported(self) -> None:
        assert GeminiAdapter().capability_gaps() == []

    def test_the_capabilities_leave_out_five_of_the_tool_and_the_five_of_the_desktop(self) -> None:
        expected = frozenset(AdapterCapability) - {
            AdapterCapability.STRUCTURED_OUTPUT,
            AdapterCapability.REASONING_LEVELS,
            AdapterCapability.TURN_LIMIT,
            AdapterCapability.SKILL_INVOCATION,
            AdapterCapability.RATE_LIMIT_ANSWER,
        }
        desktop = {"plugin-bundle", "mcp-client", "notify", "scheduled-run", "conversation"}
        expected = frozenset(capability for capability in expected if capability.value not in desktop)

        assert expected == GeminiAdapter.CAPABILITIES

    def test_no_capability_is_both_implemented_and_lacking(self) -> None:
        lacking = {lack.capability for lack in GeminiAdapter().lacks()}

        assert not (set(GeminiAdapter.CAPABILITIES) & lacking)

    def test_an_empty_folder_has_no_instruction_files(self, tmp_path: Path) -> None:
        assert GeminiAdapter().instruction_files(tmp_path) == []

    def test_a_missing_folder_has_no_instruction_files(self, tmp_path: Path) -> None:
        assert GeminiAdapter().instruction_files(tmp_path / "missing") == []

    def test_the_instruction_files_are_listed_in_order_and_left_unchanged(self, tmp_path: Path) -> None:
        agents = tmp_path / ".gemini" / "agents"
        agents.mkdir(parents=True)
        (tmp_path / "GEMINI.md").write_text("root", encoding="utf-8")
        (tmp_path / ".gemini" / "GEMINI.md").write_text("tool", encoding="utf-8")
        (agents / "b.md").write_text("b", encoding="utf-8")
        (agents / "a.md").write_text("a", encoding="utf-8")
        (agents / "notes.txt").write_text("n", encoding="utf-8")
        before = sorted(str(path.relative_to(tmp_path)) for path in tmp_path.rglob("*"))

        files = GeminiAdapter().instruction_files(tmp_path)

        assert files == [
            tmp_path / "GEMINI.md",
            tmp_path / ".gemini" / "GEMINI.md",
            tmp_path / ".gemini" / "agents" / "a.md",
            tmp_path / ".gemini" / "agents" / "b.md",
        ]
        assert sorted(str(path.relative_to(tmp_path)) for path in tmp_path.rglob("*")) == before
        assert (agents / "a.md").read_text(encoding="utf-8") == "a"

    def test_the_forbidden_actions_are_the_six_git_actions_without_repeat(self) -> None:
        actions = GeminiAdapter().forbidden_actions()

        assert actions == list(GeminiAdapter.FORBIDDEN_ACTIONS)
        assert actions == ["git commit", "git merge", "git rebase", "git stash", "git reset", "git push"]
        assert len(set(actions)) == len(actions)
        assert all(action.strip() for action in actions)
