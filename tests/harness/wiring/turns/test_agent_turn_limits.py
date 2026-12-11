from __future__ import annotations

# Standard library imports
import re
import shutil
from pathlib import Path
from typing import ClassVar, Dict, List

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from tests.harness.wiring.helpers import agent_files, agent_frontmatter, agent_path, read_json


class TestAgentTurnLimits:
    LINE: ClassVar[re.Pattern[str]] = re.compile(r"^\*\*Turn limit:\*\* (\d+) turns\.$")

    def turn_limit_problems(self, path: Path, max_turns: int) -> List[str]:
        lines = [line for line in path.read_text(encoding="utf-8").split("\n") if line.strip()]
        match = self.LINE.match(lines[-1].strip()) if lines else None
        if match is None:
            return [f"{path.name} does not end with its turn limit line, '**Turn limit:** {max_turns} turns.'."]
        stated = int(match.group(1))
        frontmatter = agent_frontmatter(path).get("maxTurns", "")
        if stated != max_turns or frontmatter != str(max_turns):
            return [f"{path.name} states {stated} turns, its maxTurns is {frontmatter} and the setting is {max_turns}."]
        return []

    def agent_settings(self) -> Dict[str, JsonValue]:
        agents = read_json(".claude/harness.json").get("agents", {})
        assert isinstance(agents, dict), "harness.json has no 'agents' table."
        return agents

    def copy_with(self, tmp_path: Path, last_line: str) -> Path:
        copy = tmp_path / "planner.md"
        shutil.copy(agent_path("planner"), copy)
        text = copy.read_text(encoding="utf-8").rstrip("\n")
        kept = [line for line in text.split("\n") if not line.startswith("**Turn limit:**")]
        body = "\n".join(kept) + "\n"
        copy.write_text(body + (last_line + "\n" if last_line else ""), encoding="utf-8")
        return copy

    @pytest.mark.parametrize("path", agent_files(), ids=lambda path: path.stem)
    def test_every_agent_ends_with_its_turn_limit(self, path: Path) -> None:
        settings = self.agent_settings()
        assert path.stem in settings, f"{path.stem} has no entry under agents in harness.json."
        entry = settings[path.stem]
        assert isinstance(entry, dict)
        max_turns = entry["max_turns"]
        assert isinstance(max_turns, int)
        assert self.turn_limit_problems(path, max_turns) == []

    def test_a_copy_with_another_number_is_found(self, tmp_path: Path) -> None:
        turns = int(agent_frontmatter(agent_path("planner"))["maxTurns"])
        copy = self.copy_with(tmp_path, f"**Turn limit:** {turns + 1} turns.")
        assert len(self.turn_limit_problems(copy, turns)) == 1

    def test_a_copy_without_the_line_is_found(self, tmp_path: Path) -> None:
        turns = int(agent_frontmatter(agent_path("planner"))["maxTurns"])
        copy = self.copy_with(tmp_path, "")
        assert len(self.turn_limit_problems(copy, turns)) == 1

    def test_a_matching_copy_gives_no_problem(self, tmp_path: Path) -> None:
        turns = int(agent_frontmatter(agent_path("planner"))["maxTurns"])
        copy = self.copy_with(tmp_path, f"**Turn limit:** {turns} turns.")
        assert self.turn_limit_problems(copy, turns) == []
