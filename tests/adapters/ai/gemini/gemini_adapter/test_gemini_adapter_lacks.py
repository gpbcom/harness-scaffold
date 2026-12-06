from __future__ import annotations

# Standard library imports
from pathlib import Path

# First-party imports
from hscaffold.adapters.ai.gemini.gemini_adapter import GeminiAdapter
from hscaffold.models.ai_adapters.enums import AdapterCapability


class TestGeminiAdapterLacks:
    def test_gemini_lacks_only_structured_output_with_a_replacement_and_a_message(self) -> None:
        lacks = GeminiAdapter().lacks()

        assert [lack.capability for lack in lacks] == [AdapterCapability.STRUCTURED_OUTPUT]
        assert lacks[0].replacement.strip()
        assert lacks[0].message.strip()

    def test_no_capability_gap_is_left_unreported(self) -> None:
        assert GeminiAdapter().capability_gaps() == []

    def test_the_capabilities_are_every_one_but_structured_output(self) -> None:
        expected = frozenset(AdapterCapability) - {AdapterCapability.STRUCTURED_OUTPUT}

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
