from __future__ import annotations

# Standard library imports
from pathlib import Path

# Standard library imports
from typing import Dict, List

# Third-party imports
import pytest

# First-party imports
from hscaffold.engine.managed.override.override import OverrideFolder
from hscaffold.model.core.entry.text.text import TextEntry
from tests.engine.managed.override.override.helpers import TARGET, snapshot, write_override

NEUTRAL = ("skill/release/SKILL.md", "agent/planner.md")


class TestNeutralTargets:
    def texts(self, entries: List[TextEntry]) -> Dict[str, str]:
        return {entry.key: entry.value for entry in entries}

    def write_all(self, root: Path) -> None:
        for target in (*NEUTRAL, TARGET):
            write_override(root, target, b"mine\n")

    def test_the_neutral_folders_are_the_agent_and_skill_ones(self) -> None:
        assert OverrideFolder.NEUTRAL_FOLDERS == ("agent", "skill")

    @pytest.mark.parametrize(
        ("target", "neutral"),
        [
            pytest.param("agent/planner.md", True, id="agent"),
            pytest.param("skill/release/SKILL.md", True, id="skill"),
            pytest.param(TARGET, False, id="tool-agent"),
            pytest.param(".agents/skills/release/SKILL.md", False, id="tool-skill"),
            pytest.param("AGENTS.md", False, id="root-file"),
            pytest.param("agents/planner.md", False, id="plural-folder"),
            pytest.param("docs/agent/planner.md", False, id="deeper-folder"),
        ],
    )
    def test_a_target_is_neutral_by_its_first_folder(
        self, override_folder: OverrideFolder, target: str, neutral: bool
    ) -> None:
        assert override_folder.is_neutral(target) is neutral

    def test_the_neutral_targets_are_listed_sorted(self, scope_root: Path, override_folder: OverrideFolder) -> None:
        self.write_all(scope_root)
        assert override_folder.neutral_targets() == ["agent/planner.md", "skill/release/SKILL.md"]

    def test_a_scope_without_overrides_has_no_neutral_target(self, override_folder: OverrideFolder) -> None:
        assert override_folder.neutral_targets() == []

    def test_the_targets_leave_the_neutral_ones_out(self, scope_root: Path, override_folder: OverrideFolder) -> None:
        self.write_all(scope_root)
        assert override_folder.targets() == [TARGET]

    def test_a_neutral_override_is_never_an_orphan(self, scope_root: Path, override_folder: OverrideFolder) -> None:
        self.write_all(scope_root)
        assert override_folder.orphans([]) == [TARGET]

    def test_a_tool_override_still_applies_beside_neutral_ones(
        self, scope_root: Path, override_folder: OverrideFolder
    ) -> None:
        self.write_all(scope_root)
        before = snapshot(scope_root)
        report = override_folder.merge_all({TARGET: "plain\n"})
        assert self.texts(report.merged) == {TARGET: "mine\n"}
        assert report.applied == [TARGET]
        assert self.texts(report.skipped) == {}
        assert report.orphans == []
        assert snapshot(scope_root) == before

    @pytest.mark.parametrize("target", NEUTRAL)
    def test_a_neutral_override_is_still_read(
        self, scope_root: Path, override_folder: OverrideFolder, target: str
    ) -> None:
        write_override(scope_root, target, b"mine\n")
        override = override_folder.read(target)
        assert override is not None
        assert override.content == "mine\n"
