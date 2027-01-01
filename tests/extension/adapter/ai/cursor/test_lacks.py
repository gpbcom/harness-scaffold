from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import List

# Third-party imports
import pytest

# First-party imports
from hscaffold.extension.adapter.ai.cursor.cursor import CursorAdapter
from hscaffold.extension.adapter.ai.tool import AiToolAdapter
from hscaffold.model.extension.adapter.ai.enums import AdapterCapability
from hscaffold.model.extension.adapter.ai.exception import SEAdapterOutputUnreadable
from hscaffold.model.extension.adapter.ai.lack.lack import Lack
from hscaffold.model.extension.adapter.ai.run.enums import AgentTier
from hscaffold.model.extension.catalog.enums import ReasoningLevel


def _tree(root: Path) -> None:
    for name in (
        "AGENTS.md",
        ".cursor/rules/b.mdc",
        ".cursor/rules/a.mdc",
        ".cursor/rules/notes.txt",
        ".grok/rules/x.md",
        ".cursor/agents/planner.md",
        "CLAUDE.md",
    ):
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("x", encoding="utf-8")
    (root / ".cursor" / "rules" / "sub.mdc").mkdir()


def _paths(root: Path) -> List[Path]:
    return sorted(root.rglob("*"))


class TestCursorAdapterLacks:
    def test_what_cursor_lacks_is_listed_in_order(self) -> None:
        lacks = CursorAdapter().lacks()

        found = [lack.capability for lack in lacks]
        assert found.count(AdapterCapability.SKILL_INVOCATION) == 1
        assert [capability for capability in found if capability != AdapterCapability.SKILL_INVOCATION] == [
            AdapterCapability.STRUCTURED_OUTPUT,
            AdapterCapability.TIERS,
            AdapterCapability.TOOL_LIMITS,
            AdapterCapability.RATE_LIMIT_ANSWER,
            AdapterCapability.REASONING_LEVELS,
            AdapterCapability.TURN_LIMIT,
            *[capability for capability, _, _ in AiToolAdapter.DESKTOP_LACKS],
        ]
        assert all(lack.replacement.strip() and lack.message.strip() for lack in lacks)
        assert all("Cursor" in lack.message for lack in lacks)

    def test_the_missing_rate_limit_answer_is_listed_as_a_lack_and_nothing_is_marked(self) -> None:
        adapter = CursorAdapter()
        found = [lack for lack in adapter.lacks() if lack.capability == AdapterCapability.RATE_LIMIT_ANSWER]

        assert found == [
            Lack(
                capability=AdapterCapability.RATE_LIMIT_ANSWER,
                replacement="A rate-limited run ends as a failed run, and no hold is reported from the tool.",
                message=(
                    "Cursor does not tell a rate-limit answer. "
                    "A rate-limited run ends as a failed run, and no hold is reported from the tool."
                ),
            )
        ]
        assert adapter.output_reader.tells_rate_limit() is False

    def test_the_five_default_desktop_lacks_end_the_list_and_the_profile_has_none(self) -> None:
        adapter = CursorAdapter()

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

    def test_the_capabilities_are_the_seven_of_the_interface(self) -> None:
        expected = frozenset(
            {
                AdapterCapability.INSTRUCTIONS,
                AdapterCapability.AGENTS,
                AdapterCapability.SKILLS,
                AdapterCapability.COMMANDS,
                AdapterCapability.HOOKS,
                AdapterCapability.PERMISSIONS,
                AdapterCapability.HEADLESS,
            }
        )

        assert expected == CursorAdapter.CAPABILITIES

    def test_no_capability_gap_is_left_unreported(self) -> None:
        assert CursorAdapter().capability_gaps() == []

    def test_no_capability_is_both_implemented_and_lacking(self) -> None:
        lacking = {lack.capability for lack in CursorAdapter().lacks()}

        assert not (set(CursorAdapter.CAPABILITIES) & lacking)

    @pytest.mark.parametrize("tier", list(AgentTier))
    def test_every_tier_runs_on_the_default_model(self, tier: AgentTier) -> None:
        assert CursorAdapter().model_for_tier(tier) == "default"

    def test_the_catalogue_provider_is_cursor(self) -> None:
        assert CursorAdapter.CATALOG_PROVIDER == "cursor"

    @pytest.mark.parametrize("level", list(ReasoningLevel))
    def test_cursor_has_no_setting_for_any_reasoning_level(self, level: ReasoningLevel) -> None:
        assert CursorAdapter().setting_for_reasoning(level) is None

    def test_an_empty_folder_has_no_instruction_files(self, tmp_path: Path) -> None:
        assert CursorAdapter().instruction_files(tmp_path) == []

    def test_a_missing_folder_has_no_instruction_files(self, tmp_path: Path) -> None:
        assert CursorAdapter().instruction_files(tmp_path / "missing") == []

    def test_the_instruction_files_are_listed_in_order(self, tmp_path: Path) -> None:
        _tree(tmp_path)

        assert CursorAdapter().instruction_files(tmp_path) == [
            tmp_path / "AGENTS.md",
            tmp_path / ".cursor" / "rules" / "a.mdc",
            tmp_path / ".cursor" / "rules" / "b.mdc",
            tmp_path / ".grok" / "rules" / "x.md",
            tmp_path / ".cursor" / "agents" / "planner.md",
        ]

    def test_listing_the_instruction_files_writes_nothing(self, tmp_path: Path) -> None:
        _tree(tmp_path)
        before = _paths(tmp_path)

        CursorAdapter().instruction_files(tmp_path)

        assert _paths(tmp_path) == before

    def test_a_text_answer_is_read(self) -> None:
        assert CursorAdapter().read_output("Done.\n", "", 0).text == "Done."

    def test_a_json_object_answer_is_the_result(self) -> None:
        output = CursorAdapter().read_output('{"verdict": "approved"}', "", 0)

        assert output.model_dump()["result"] == {"verdict": "approved"}

    def test_a_non_zero_exit_code_is_refused(self) -> None:
        with pytest.raises(SEAdapterOutputUnreadable) as caught:
            CursorAdapter().read_output("x", "", 1)

        assert caught.value.adapter_id == "cursor"

    def test_the_forbidden_actions_are_the_git_writes(self) -> None:
        assert CursorAdapter().forbidden_actions() == [
            "git commit",
            "git merge",
            "git rebase",
            "git stash",
            "git reset",
            "git push",
        ]

    def test_changing_the_forbidden_actions_does_not_change_the_next_call(self) -> None:
        adapter = CursorAdapter()
        adapter.forbidden_actions().append("rm")

        assert "rm" not in adapter.forbidden_actions()
