from __future__ import annotations

from pathlib import Path

import pytest

from bootstrap_harness.reports.progress.live.turn_limits import TurnLimits


def an_agent(root: Path, name: str, text: str) -> Path:
    root.joinpath(f"{name}.md").write_text(text, encoding="utf-8")
    return root


class TestTurnLimits:
    def test_the_limit_is_the_max_turns_of_the_front_matter(self, tmp_path: Path) -> None:
        an_agent(tmp_path, "implementer", "---\nname: implementer\nmaxTurns: 80\n---\nBody.\n")
        assert TurnLimits(tmp_path).limit_of("implementer") == 80

    def test_a_missing_file_has_no_limit(self, tmp_path: Path) -> None:
        assert TurnLimits(tmp_path).limit_of("ghost") is None

    def test_a_front_matter_without_max_turns_has_no_limit(self, tmp_path: Path) -> None:
        an_agent(tmp_path, "planner", "---\nname: planner\n---\nBody.\n")
        assert TurnLimits(tmp_path).limit_of("planner") is None

    def test_an_empty_type_has_no_limit(self, tmp_path: Path) -> None:
        an_agent(tmp_path, "implementer", "---\nmaxTurns: 80\n---\n")
        assert TurnLimits(tmp_path).limit_of("") is None

    @pytest.mark.parametrize("below", ["maxTurns: 80", "  maxTurns: 80"], ids=["flush", "indented"])
    def test_a_max_turns_line_below_the_front_matter_is_ignored(self, tmp_path: Path, below: str) -> None:
        an_agent(tmp_path, "implementer", f"---\nname: implementer\n---\n{below}\n")
        assert TurnLimits(tmp_path).limit_of("implementer") is None

    def test_the_planner_of_the_repository_is_limited_to_forty_turns(self) -> None:
        assert TurnLimits().limit_of("planner") == 40
